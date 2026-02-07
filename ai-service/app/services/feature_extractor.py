"""
特征提取器

新架构: YOLOv8 检测 + ConvNeXt-Base 特征提取
流程: 原始图片 → YOLOv8 检测裁剪 → ConvNeXt-Base → 512 维特征向量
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
    """特征提取器: YOLOv8 检测 + 微调模型 / 预训练 ViT"""

    def __init__(self):
        self.device = torch.device(settings.DEVICE if torch.cuda.is_available() else "cpu")
        self.processor = None
        self.detector = None
        self.model, self.use_finetuned, self.feature_dim = self._load_model()
        self.transform = self._get_transform()

        # 加载 YOLOv8 检测器（可选）
        if getattr(settings, 'USE_DETECTION', True):
            self._load_detector()

        logger.info(
            f"特征提取器初始化完成, 设备: {self.device}, "
            f"使用微调: {self.use_finetuned}, 特征维度: {self.feature_dim}, "
            f"检测器: {'已加载' if self.detector else '未启用'}"
        )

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
            logger.warning("ultralytics 未安装，跳过 YOLOv8 检测器（pip install ultralytics）")
        except Exception as e:
            logger.warning(f"YOLOv8 加载失败: {e}")

    def _detect_and_crop(self, image: Image.Image, padding: float = 0.1) -> Image.Image:
        """使用 YOLOv8 检测狗并裁剪"""
        if self.detector is None:
            return image

        try:
            DOG_CLASS_ID = 16  # COCO 中 dog 的类别
            results = self.detector.predict(
                source=image, conf=0.3, device=str(self.device),
                classes=[DOG_CLASS_ID], verbose=False,
            )

            if results and len(results) > 0 and len(results[0].boxes) > 0:
                # 取最大的检测框
                boxes = results[0].boxes
                areas = []
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    areas.append((x2 - x1) * (y2 - y1))

                best_idx = max(range(len(areas)), key=lambda i: areas[i])
                x1, y1, x2, y2 = boxes[best_idx].xyxy[0].cpu().numpy()
                w, h = x2 - x1, y2 - y1

                # 扩展边界框
                img_w, img_h = image.size
                pad_w, pad_h = int(w * padding), int(h * padding)
                x1 = max(0, int(x1 - pad_w))
                y1 = max(0, int(y1 - pad_h))
                x2 = min(img_w, int(x2 + pad_w))
                y2 = min(img_h, int(y2 + pad_h))

                cropped = image.crop((x1, y1, x2, y2))
                logger.debug(f"检测到狗: ({x1},{y1},{x2},{y2}), 裁剪尺寸: {cropped.size}")
                return cropped

            logger.debug("未检测到狗，使用原图")
            return image
        except Exception as e:
            logger.warning(f"检测失败: {e}，使用原图")
            return image

    def _load_model(self):
        """根据配置加载模型"""
        use_finetuned = getattr(settings, "USE_FINETUNED_MODEL", True)
        if not use_finetuned:
            logger.info("配置为使用预训练 ViT（768 维）")
            return self._load_pretrained_vit()

        finetuned_path = getattr(settings, "FINETUNED_MODEL_PATH", None) or os.environ.get(
            "FINETUNED_MODEL_PATH", ""
        )
        # 依次尝试默认路径
        default_paths = [
            r"D:\models\dog_convnext_arcface\dog_feature_extractor.pth",
            r"D:\models\dog_vit_finetuned\dog_feature_extractor.pth",
        ]
        if not finetuned_path:
            for p in default_paths:
                if os.path.exists(p):
                    finetuned_path = p
                    break

        if finetuned_path and os.path.exists(finetuned_path):
            return self._load_finetuned_model(finetuned_path)
        logger.warning("未找到微调模型，回退到预训练 ViT")
        return self._load_pretrained_vit()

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
            logger.info(f"已加载微调模型: {model_path}, backbone={model_name}, 特征维度: {embedding_dim}")
            return model, True, embedding_dim
        except Exception as e:
            logger.warning(f"加载微调模型失败: {e}，回退到预训练 ViT")
            return self._load_pretrained_vit()

    def _load_pretrained_vit(self):
        """加载预训练 ViT"""
        try:
            from transformers import ViTModel, ViTImageProcessor
            model_path = getattr(settings, "MODEL_PATH", None) or r"D:\models\vit-base-patch16-224"
            self.processor = ViTImageProcessor.from_pretrained(model_path)
            model = ViTModel.from_pretrained(model_path)
            model.eval()
            model.to(self.device)
            logger.info(f"预训练模型加载成功: {model_path}")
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

    async def extract_from_image(self, image_bytes: bytes) -> np.ndarray:
        """从图片提取特征（带检测裁剪）"""
        try:
            image = Image.open(BytesIO(image_bytes))
            if image.mode != "RGB":
                image = image.convert("RGB")

            # YOLOv8 检测并裁剪狗区域
            image = self._detect_and_crop(image)

            if self.use_finetuned:
                image_tensor = self.transform(image).unsqueeze(0).to(self.device)
                with torch.no_grad():
                    features = self.model.extract_features(image_tensor).squeeze(0)
                features_np = features.cpu().numpy()
            else:
                if self.processor:
                    inputs = self.processor(images=image, return_tensors="pt")
                    image_tensor = inputs["pixel_values"].to(self.device)
                else:
                    image_tensor = self.transform(image).unsqueeze(0).to(self.device)
                with torch.no_grad():
                    outputs = self.model(image_tensor)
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
        except Exception as e:
            logger.error(f"图片特征提取失败: {str(e)}")
            raise

    async def extract_from_video(self, video_bytes: bytes) -> np.ndarray:
        """从视频提取特征（未实现）"""
        raise NotImplementedError("视频特征提取功能待实现")
