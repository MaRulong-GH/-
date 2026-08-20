"""
双模型特征提取器

架构:
  主模型（整体 Re-ID）: YOLOv8 检测 + ConvNeXt-Base → 512 维
  鼻纹模型（鼻纹 Re-ID）: ConvNeXt-Base → 512 维（独立权重）

注册时: 根据 vectorType 选择模型
搜索时: 两路都跑，按权重融合
"""
import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import numpy as np
from io import BytesIO
from app.core.config import settings
import logging
import os

logger = logging.getLogger(__name__)


class FeatureExtractor:
    """双模型特征提取器"""

    def __init__(self):
        self.device = torch.device(settings.DEVICE if torch.cuda.is_available() else "cpu")
        self.processor = None
        self.detector = None

        # 主模型（整体 Re-ID）
        self.model, self.use_finetuned, self.feature_dim = self._load_model()
        self.transform = self._get_transform()

        # 鼻纹模型（独立权重）
        self.nose_model = None
        self.nose_feature_dim = settings.NOSE_FEATURE_DIM
        if settings.NOSE_MODEL_ENABLED:
            self._load_nose_model()

        # YOLOv8 检测器
        if getattr(settings, 'USE_DETECTION', True):
            self._load_detector()

        logger.info(
            f"特征提取器初始化完成, 设备: {self.device}, "
            f"主模型: finetuned={self.use_finetuned}, dim={self.feature_dim}, "
            f"鼻纹模型: {'已加载' if self.nose_model else '未启用'}, "
            f"检测器: {'已加载' if self.detector else '未启用'}"
        )

    # ==================== 模型加载 ====================

    def _load_nose_model(self):
        """加载鼻纹专用模型"""
        nose_path = settings.NOSE_MODEL_PATH
        if not nose_path or not os.path.exists(nose_path):
            logger.warning(f"鼻纹模型不存在: {nose_path}，鼻纹识别将不可用")
            return

        try:
            from app.services.dog_feature_model import DogFeatureExtractor as DogModel

            checkpoint = torch.load(nose_path, map_location=self.device)
            config = checkpoint.get("config", {})
            model_name = config.get("model_name", "convnext_base.fb_in22k_ft_in1k")
            embedding_dim = config.get("embedding_dim", 512)
            feature_dim = config.get("feature_dim", 1024)

            model = DogModel(
                model_name=model_name,
                pretrained=False,
                feature_dim=feature_dim,
                embedding_dim=embedding_dim,
            )
            model.load_state_dict(checkpoint["model_state_dict"])
            model.to(self.device)
            model.eval()

            self.nose_model = model
            self.nose_feature_dim = embedding_dim
            logger.info(f"鼻纹模型已加载: {nose_path}, backbone={model_name}, dim={embedding_dim}")
        except Exception as e:
            logger.warning(f"鼻纹模型加载失败: {e}")
            self.nose_model = None

    def _load_detector(self):
        """加载 YOLOv8 检测器"""
        try:
            from ultralytics import YOLO
            model_name = getattr(settings, 'YOLO_MODEL', 'yolov8n.pt')
            yolo_path = getattr(settings, 'YOLO_MODEL_PATH', None)
            load_path = yolo_path if yolo_path and os.path.exists(yolo_path) else model_name
            self.detector = YOLO(load_path)
            logger.info(f"YOLOv8 检测器已加载: {load_path}")
        except ImportError:
            logger.warning("ultralytics 未安装，跳过 YOLOv8 检测器")
        except Exception as e:
            logger.warning(f"YOLOv8 加载失败: {e}")

    def _load_model(self):
        """仅根据 Settings 加载主模型（整体 Re-ID），不搜索代码内置路径。"""
        use_finetuned = getattr(settings, "USE_FINETUNED_MODEL", True)
        if not use_finetuned:
            logger.info("USE_FINETUNED_MODEL=false，使用配置的预训练 ViT")
            return self._load_pretrained_vit()

        finetuned_path = self._normalize_configured_path(
            getattr(settings, "FINETUNED_MODEL_PATH", None)
        )
        if finetuned_path and os.path.isfile(finetuned_path):
            return self._load_finetuned_model(finetuned_path)

        if finetuned_path:
            logger.warning(
                "配置的微调模型不存在或不是文件: %s，回退到配置的预训练 ViT",
                finetuned_path,
            )
        else:
            logger.warning("未配置 FINETUNED_MODEL_PATH，回退到配置的预训练 ViT")
        return self._load_pretrained_vit()

    @staticmethod
    def _normalize_configured_path(value):
        """规范化配置中的本地路径；空值保持为 None。"""
        if value is None:
            return None
        path = str(value).strip()
        if not path:
            return None
        return os.path.normpath(os.path.expandvars(os.path.expanduser(path)))

    def _load_finetuned_model(self, model_path: str):
        """加载微调模型（自动识别 ViT / ConvNeXt）"""
        try:
            from app.services.dog_feature_model import DogFeatureExtractor as DogModel

            checkpoint = torch.load(model_path, map_location=self.device)
            config = checkpoint.get("config", {})
            model_name = config.get("model_name", "vit_base_patch16_224")
            embedding_dim = config.get("embedding_dim", 512)
            feature_dim = config.get("feature_dim", 768)

            model = DogModel(
                model_name=model_name,
                pretrained=False,
                feature_dim=feature_dim,
                embedding_dim=embedding_dim,
            )
            model.load_state_dict(checkpoint["model_state_dict"])
            model.to(self.device)
            model.eval()
            logger.info(f"主模型已加载: {model_path}, backbone={model_name}, dim={embedding_dim}")
            return model, True, embedding_dim
        except Exception as e:
            logger.warning(f"加载微调模型失败: {e}，回退到预训练 ViT")
            return self._load_pretrained_vit()

    def _load_pretrained_vit(self):
        """从 MODEL_PATH 或 MODEL_NAME 加载预训练 ViT（回退方案）。"""
        try:
            from transformers import ViTModel, ViTImageProcessor

            local_model_path = self._normalize_configured_path(
                getattr(settings, "MODEL_PATH", None)
            )
            if local_model_path:
                if not os.path.isdir(local_model_path):
                    raise FileNotFoundError(
                        "MODEL_PATH 配置的本地 ViT 模型目录不存在: "
                        f"{local_model_path}"
                    )
                model_source = local_model_path
                local_files_only = True
            else:
                model_source = str(getattr(settings, "MODEL_NAME", "") or "").strip()
                if not model_source:
                    raise RuntimeError(
                        "未配置预训练 ViT：请在 config.py 或 .env 中设置 "
                        "MODEL_PATH（本地模型目录）或 MODEL_NAME（Hugging Face 仓库 ID）"
                    )
                local_files_only = False

            logger.info(
                "正在加载预训练 ViT: source=%s, local_only=%s",
                model_source,
                local_files_only,
            )
            self.processor = ViTImageProcessor.from_pretrained(
                model_source,
                local_files_only=local_files_only,
            )
            model = ViTModel.from_pretrained(
                model_source,
                local_files_only=local_files_only,
            )
            model.eval()
            model.to(self.device)
            logger.info(f"预训练 ViT 加载成功: {model_source}")
            return model, False, settings.FEATURE_DIM
        except Exception as e:
            logger.error(f"模型加载失败: {str(e)}")
            raise

    def _get_transform(self):
        """图像预处理"""
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

    # ==================== YOLO 检测 + 裁剪 ====================

    def _detect_and_crop(self, image: Image.Image, padding: float = 0.1):
        """使用 YOLOv8 检测狗并裁剪，返回 (裁剪图, bbox) 或 (原图, None)"""
        if self.detector is None:
            return image, None

        try:
            DOG_CLASS_ID = 16
            results = self.detector.predict(
                source=image, conf=0.3, device=str(self.device),
                classes=[DOG_CLASS_ID], verbose=False,
            )

            if results and len(results) > 0 and len(results[0].boxes) > 0:
                boxes = results[0].boxes
                areas = []
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    areas.append((x2 - x1) * (y2 - y1))

                best_idx = max(range(len(areas)), key=lambda i: areas[i])
                x1, y1, x2, y2 = boxes[best_idx].xyxy[0].cpu().numpy()
                w, h = x2 - x1, y2 - y1

                img_w, img_h = image.size
                pad_w, pad_h = int(w * padding), int(h * padding)
                x1 = max(0, int(x1 - pad_w))
                y1 = max(0, int(y1 - pad_h))
                x2 = min(img_w, int(x2 + pad_w))
                y2 = min(img_h, int(y2 + pad_h))

                cropped = image.crop((x1, y1, x2, y2))
                return cropped, (x1, y1, x2, y2)

            return image, None
        except Exception as e:
            logger.warning(f"检测失败: {e}，使用原图")
            return image, None

    def _crop_nose_region(self, dog_image: Image.Image, bbox=None) -> Image.Image:
        """从狗的裁剪图中提取鼻纹区域（中心偏上 40% 区域）"""
        w, h = dog_image.size
        nose_x1 = int(w * 0.2)
        nose_y1 = int(h * 0.15)
        nose_x2 = int(w * 0.8)
        nose_y2 = int(h * 0.55)
        nose_crop = dog_image.crop((nose_x1, nose_y1, nose_x2, nose_y2))
        return nose_crop

    def _assess_nose_quality(self, nose_image: Image.Image) -> dict:
        """
        评估鼻纹图像质量

        返回:
          {
            "quality": "clear" | "blurry" | "too_small",
            "sharpness": float,    # Laplacian 方差
            "size": (w, h),
          }
        """
        w, h = nose_image.size
        min_size = settings.NOSE_QUALITY_SIZE_MIN

        if w < min_size or h < min_size:
            return {"quality": "too_small", "sharpness": 0.0, "size": (w, h)}

        # 转灰度 → Laplacian 方差（越高越清晰）
        gray = np.array(nose_image.convert("L"), dtype=np.float64)
        # 3x3 Laplacian kernel 的近似：中心 -4，上下左右各 1
        laplacian = (
            gray[:-2, 1:-1] + gray[2:, 1:-1] +
            gray[1:-1, :-2] + gray[1:-1, 2:] -
            4 * gray[1:-1, 1:-1]
        )
        sharpness = float(np.var(laplacian))

        threshold = settings.NOSE_QUALITY_SHARP_THRESHOLD
        quality = "clear" if sharpness >= threshold else "blurry"

        logger.debug(f"鼻纹质量评估: sharpness={sharpness:.1f}, threshold={threshold}, quality={quality}, size={w}x{h}")
        return {"quality": quality, "sharpness": sharpness, "size": (w, h)}

    # ==================== 特征提取 ====================

    def _extract_with_model(self, image: Image.Image, model, use_finetuned: bool) -> np.ndarray:
        """用指定模型提取特征"""
        if use_finetuned:
            image_tensor = self.transform(image).unsqueeze(0).to(self.device)
            with torch.no_grad():
                features = model.extract_features(image_tensor).squeeze(0)
            return features.cpu().numpy().astype(np.float32)
        else:
            if self.processor:
                inputs = self.processor(images=image, return_tensors="pt")
                image_tensor = inputs["pixel_values"].to(self.device)
            else:
                image_tensor = self.transform(image).unsqueeze(0).to(self.device)
            with torch.no_grad():
                outputs = model(image_tensor)
                features = outputs.last_hidden_state[:, 0, :].squeeze()
                features = F.normalize(features, p=2, dim=0)
            features_np = features.cpu().numpy()
            if len(features_np) != settings.FEATURE_DIM:
                if len(features_np) > settings.FEATURE_DIM:
                    features_np = features_np[:settings.FEATURE_DIM]
                else:
                    padding = np.zeros(settings.FEATURE_DIM - len(features_np))
                    features_np = np.concatenate([features_np, padding])
            return features_np.astype(np.float32)

    def _extract_nose_features(self, image: Image.Image) -> np.ndarray:
        """用鼻纹模型提取特征"""
        image_tensor = self.transform(image).unsqueeze(0).to(self.device)
        with torch.no_grad():
            features = self.nose_model.extract_features(image_tensor).squeeze(0)
        return features.cpu().numpy().astype(np.float32)

    # ==================== 公开接口 ====================

    async def extract_from_image(self, image_bytes: bytes, vector_type: str = "FRONT") -> np.ndarray:
        """
        提取特征（注册用）

        vector_type:
          NOSE  → 用鼻纹模型
          FRONT/SIDE/其他 → 用主模型（带 YOLO 裁剪）
        """
        try:
            image = Image.open(BytesIO(image_bytes))
            if image.mode != "RGB":
                image = image.convert("RGB")

            if vector_type == "NOSE" and self.nose_model is not None:
                return self._extract_nose_features(image)

            # 非鼻纹：YOLO 裁剪 + 主模型
            dog_image, _ = self._detect_and_crop(image)
            return self._extract_with_model(dog_image, self.model, self.use_finetuned)
        except Exception as e:
            logger.error(f"图片特征提取失败: {str(e)}")
            raise

    async def extract_dual(self, image_bytes: bytes):
        """
        智能双路提取（搜索用）

        策略：
          1. 先分析原图：如果图片本身就是鼻纹特写（无法 YOLO 检出狗），直接用鼻纹模型
          2. 如果 YOLO 检出狗，裁剪整体 + 尝试切割鼻纹区域
          3. 对鼻纹区域做质量评估 → clear / blurry / too_small / none

        返回:
          {
            "body_features": np.ndarray | None,
            "nose_features": np.ndarray | None,
            "has_nose": bool,
            "nose_quality": "clear" | "blurry" | "too_small" | "none",
            "nose_sharpness": float,
            "is_nose_only": bool,    # 原图就是纯鼻纹照
          }
        """
        try:
            image = Image.open(BytesIO(image_bytes))
            if image.mode != "RGB":
                image = image.convert("RGB")

            # 1. YOLO 检测
            dog_image, bbox = self._detect_and_crop(image)

            # 2. 提取整体特征（无论如何都做）
            body_features = self._extract_with_model(dog_image, self.model, self.use_finetuned)

            # 3. 鼻纹路径
            nose_features = None
            nose_quality_info = {"quality": "none", "sharpness": 0.0, "size": (0, 0)}
            is_nose_only = False

            if self.nose_model is not None:
                nose_crop = None

                if bbox is not None:
                    # YOLO 检出狗 → 从整体图中切割鼻纹
                    try:
                        nose_crop = self._crop_nose_region(dog_image)
                    except Exception as e:
                        logger.warning(f"鼻纹区域切割失败: {e}")
                else:
                    # YOLO 未检出狗 → 可能原图就是鼻纹特写，直接用原图
                    nose_crop = image
                    is_nose_only = True
                    logger.debug("YOLO 未检出狗，尝试将原图作为鼻纹照处理")

                if nose_crop is not None:
                    nose_quality_info = self._assess_nose_quality(nose_crop)

                    if nose_quality_info["quality"] in ("clear", "blurry"):
                        try:
                            nose_features = self._extract_nose_features(nose_crop)
                            logger.debug(
                                f"鼻纹提取成功: quality={nose_quality_info['quality']}, "
                                f"sharpness={nose_quality_info['sharpness']:.1f}, "
                                f"size={nose_crop.size}"
                            )
                        except Exception as e:
                            logger.warning(f"鼻纹特征提取失败: {e}")
                            nose_quality_info = {"quality": "none", "sharpness": 0.0, "size": (0, 0)}

            has_nose = nose_features is not None

            return {
                "body_features": body_features,
                "nose_features": nose_features,
                "has_nose": has_nose,
                "nose_quality": nose_quality_info["quality"],
                "nose_sharpness": nose_quality_info["sharpness"],
                "is_nose_only": is_nose_only,
            }
        except Exception as e:
            logger.error(f"双路特征提取失败: {str(e)}")
            raise

    async def extract_from_video(self, video_bytes: bytes) -> np.ndarray:
        """从视频提取特征（未实现）"""
        raise NotImplementedError("视频特征提取功能待实现")
