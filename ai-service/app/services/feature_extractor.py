import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import numpy as np
import cv2
from io import BytesIO
from app.core.config import settings
import logging
import os

logger = logging.getLogger(__name__)


class FeatureExtractor:
    """特征提取器：优先使用微调模型（checkpoint 导出），否则使用预训练 ViT"""

    def __init__(self):
        self.device = torch.device(settings.DEVICE if torch.cuda.is_available() else "cpu")
        self.processor = None
        self.model, self.use_finetuned, self.feature_dim = self._load_model()
        self.transform = self._get_transform()
        logger.info(
            f"特征提取器初始化完成，设备: {self.device}, 模型: {settings.MODEL_NAME}, "
            f"使用微调: {self.use_finetuned}, 特征维度: {self.feature_dim}"
        )

    def _load_model(self):
        """根据 USE_FINETUNED_MODEL 加载微调模型或预训练 ViT"""
        use_finetuned = getattr(settings, "USE_FINETUNED_MODEL", True)
        if not use_finetuned:
            logger.info("配置为使用预训练 ViT（768 维）")
            return self._load_pretrained_vit()

        finetuned_path = getattr(settings, "FINETUNED_MODEL_PATH", None) or os.environ.get(
            "FINETUNED_MODEL_PATH", ""
        )
        if not finetuned_path and os.path.exists(r"D:\models\dog_vit_finetuned\dog_feature_extractor.pth"):
            finetuned_path = r"D:\models\dog_vit_finetuned\dog_feature_extractor.pth"
        if finetuned_path and os.path.exists(finetuned_path):
            return self._load_finetuned_model(finetuned_path)
        logger.warning("未找到微调模型，回退到预训练 ViT")
        return self._load_pretrained_vit()

    def _load_finetuned_model(self, model_path: str):
        """加载训练导出的微调模型（512 维）"""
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
            logger.info(f"已加载微调模型: {model_path}, 特征维度: {embedding_dim}")
            return model, True, embedding_dim
        except Exception as e:
            logger.warning(f"加载微调模型失败: {e}，回退到预训练 ViT")
            return self._load_pretrained_vit()

    def _load_pretrained_vit(self):
        """加载 HuggingFace 预训练 ViT（768 维）"""
        try:
            from transformers import ViTModel, ViTImageProcessor

            model_path = getattr(settings, "MODEL_PATH", None) or r"D:\models\vit-base-patch16-224"
            logger.info(f"正在从本地加载预训练模型: {model_path}")

            self.processor = ViTImageProcessor.from_pretrained(model_path)
            model = ViTModel.from_pretrained(model_path)
            model.eval()
            model.to(self.device)
            logger.info(f"预训练模型加载成功，设备: {self.device}")
            return model, False, settings.FEATURE_DIM
        except Exception as e:
            logger.error(f"模型加载失败: {str(e)}")
            raise

    def _get_transform(self):
        """图像预处理（与训练时一致）"""
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ])

    async def extract_from_image(self, image_bytes: bytes) -> np.ndarray:
        """
        从图片提取特征。
        若使用微调模型，输出 512 维；否则 768 维。
        """
        try:
            image = Image.open(BytesIO(image_bytes))
            if image.mode != "RGB":
                image = image.convert("RGB")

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
                        features_np = features_np[: settings.FEATURE_DIM]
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
