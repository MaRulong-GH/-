"""
猫只特征提取（独立权重路径，与 FeatureExtractor 犬逻辑解耦）。

权重默认: settings.CAT_FINETUNED_MODEL_PATH
结构: 与犬微调 checkpoint 一致，复用 DogFeatureExtractor 类加载 state_dict（仅类名历史原因，权重为猫模型）。
"""
import logging
import os
from io import BytesIO

import numpy as np
import torch
from PIL import Image
from torchvision import transforms

from app.core.config import settings

logger = logging.getLogger(__name__)


class CatFeatureExtractor:
    """猫只 ConvNeXt/ViT 微调特征提取"""

    def __init__(self):
        self.device = torch.device(settings.DEVICE if torch.cuda.is_available() else "cpu")
        self.model, self.use_finetuned, self.feature_dim = self._load_cat_model()
        self.transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ]
        )
        self.detector = None
        if getattr(settings, "CAT_USE_DETECTION", True) and getattr(settings, "USE_DETECTION", True):
            self._load_detector()

    def _load_detector(self):
        try:
            from ultralytics import YOLO

            model_name = getattr(settings, "YOLO_MODEL", "yolov8n.pt")
            yolo_path = getattr(settings, "YOLO_MODEL_PATH", None)
            load_path = yolo_path if yolo_path and os.path.exists(yolo_path) else model_name
            self.detector = YOLO(load_path)
            logger.info(f"[cat] YOLO 检测器已加载: {load_path}")
        except Exception as e:
            logger.warning(f"[cat] YOLO 未加载，将使用整图: {e}")
            self.detector = None

    def _load_cat_model(self):
        path = getattr(settings, "CAT_FINETUNED_MODEL_PATH", None) or ""
        if not path or not os.path.exists(path):
            raise FileNotFoundError(f"猫模型不存在或未配置: {path}")

        from app.services.dog_feature_model import DogFeatureExtractor as BackboneModel

        checkpoint = torch.load(path, map_location=self.device)
        config = checkpoint.get("config", {})
        model_name = config.get("model_name", "convnext_base.fb_in22k_ft_in1k")
        embedding_dim = config.get("embedding_dim", getattr(settings, "CAT_FEATURE_DIM", 512))
        feature_dim = config.get("feature_dim", 1024)

        model = BackboneModel(
            model_name=model_name,
            pretrained=False,
            feature_dim=feature_dim,
            embedding_dim=embedding_dim,
        )
        state_dict = checkpoint.get("model_state_dict") or checkpoint.get("state_dict")
        if state_dict is None:
            raise KeyError("checkpoint 中缺少 model_state_dict 或 state_dict")
        model.load_state_dict(state_dict)
        model.to(self.device)
        model.eval()
        logger.info(f"[cat] 主模型已加载: {path}, backbone={model_name}, dim={embedding_dim}")
        return model, True, embedding_dim

    def _detect_and_crop_cat(self, image: Image.Image, padding: float = 0.1):
        """YOLO COCO class=猫 裁剪；无检测则整图。"""
        if self.detector is None:
            return image, None
        try:
            cat_cls = int(getattr(settings, "CAT_YOLO_CLASS_ID", 15))
            results = self.detector.predict(
                source=image,
                conf=0.25,
                device=str(self.device),
                classes=[cat_cls],
                verbose=False,
            )
            if results and len(results[0].boxes) > 0:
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
                return image.crop((x1, y1, x2, y2)), (x1, y1, x2, y2)
        except Exception as e:
            logger.warning(f"[cat] 检测失败，使用原图: {e}")
        return image, None

    def _crop_face_like_region(self, img: Image.Image) -> Image.Image:
        """NOSE/面部特写：中心偏上裁剪（仅预处理；仍走同一猫主模型，非犬端独立鼻纹权重）。"""
        w, h = img.size
        return img.crop((int(w * 0.2), int(h * 0.15), int(w * 0.8), int(h * 0.55)))

    def _extract_with_cat_model(self, image: Image.Image) -> np.ndarray:
        image_tensor = self.transform(image).unsqueeze(0).to(self.device)
        with torch.no_grad():
            features = self.model.extract_features(image_tensor).squeeze(0)
        return features.cpu().numpy().astype(np.float32)

    async def extract_from_image(self, image_bytes: bytes, vector_type: str = "FRONT") -> np.ndarray:
        image = Image.open(BytesIO(image_bytes))
        if image.mode != "RGB":
            image = image.convert("RGB")

        vt = (vector_type or "FRONT").upper()

        if vt == "NOSE":
            sub, _ = self._detect_and_crop_cat(image)
            sub = self._crop_face_like_region(sub)
            feat = self._extract_with_cat_model(sub)
        else:
            sub, _ = self._detect_and_crop_cat(image)
            feat = self._extract_with_cat_model(sub)

        expected = int(getattr(settings, "CAT_FEATURE_DIM", self.feature_dim))
        if len(feat) != expected:
            if len(feat) > expected:
                feat = feat[:expected]
            else:
                feat = np.concatenate([feat, np.zeros(expected - len(feat), dtype=np.float32)])
        n = np.linalg.norm(feat) + 1e-8
        feat = (feat / n).astype(np.float32)
        return feat
