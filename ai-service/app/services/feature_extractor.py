import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import numpy as np
import cv2
from io import BytesIO
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class FeatureExtractor:
    """特征提取器"""
    
    def __init__(self):
        self.device = torch.device(settings.DEVICE if torch.cuda.is_available() else "cpu")
        self.processor = None
        self.model = self._load_model()
        self.transform = self._get_transform()
        logger.info(f"特征提取器初始化完成，设备: {self.device}, 模型: {settings.MODEL_NAME}")

    def _load_model(self):
        """加载Vision Transformer预训练模型"""
        try:
            from transformers import ViTModel, ViTImageProcessor

            # 使用本地模型路径
            model_path = r"D:\models\vit-base-patch16-224"
            logger.info(f"正在从本地加载模型: {model_path}")

            self.processor = ViTImageProcessor.from_pretrained(model_path)
            model = ViTModel.from_pretrained(model_path)
            model.eval()
            model.to(self.device)

            logger.info(f"模型加载成功，设备: {self.device}")
            return model
        except Exception as e:
            logger.error(f"模型加载失败: {str(e)}")
            logger.error("请检查本地模型路径是否正确以及模型文件是否存在")
            raise
    
    def _get_transform(self):
        """获取图像预处理变换"""
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    async def extract_from_image(self, image_bytes: bytes) -> np.ndarray:
        """
        从图片提取特征（使用Vision Transformer）
        
        Args:
            image_bytes: 图片字节流
        
        Returns:
            特征向量 (numpy array)
        """
        try:
            # 读取图片
            image = Image.open(BytesIO(image_bytes))
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # 使用ViT的processor进行预处理
            if self.processor:
                inputs = self.processor(images=image, return_tensors="pt")
                image_tensor = inputs['pixel_values'].to(self.device)
            else:
                # 备用预处理方法
                image_tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            # 特征提取
            with torch.no_grad():
                outputs = self.model(image_tensor)
                # ViT模型返回的last_hidden_state形状为 [batch_size, num_patches, hidden_size]
                # 使用CLS token的特征（第一个token）
                features = outputs.last_hidden_state[:, 0, :].squeeze()
                # L2归一化
                features = F.normalize(features, p=2, dim=0)
            
            # 转换为numpy数组
            features_np = features.cpu().numpy()
            
            # 如果维度不匹配，进行调整
            if len(features_np) != settings.FEATURE_DIM:
                if len(features_np) > settings.FEATURE_DIM:
                    features_np = features_np[:settings.FEATURE_DIM]
                else:
                    padding = np.zeros(settings.FEATURE_DIM - len(features_np))
                    features_np = np.concatenate([features_np, padding])
            
            return features_np
        except Exception as e:
            logger.error(f"图片特征提取失败: {str(e)}")
            raise
    
    async def extract_from_video(self, video_bytes: bytes) -> np.ndarray:
        """
        从视频提取特征（提取关键帧后融合）
        
        Args:
            video_bytes: 视频字节流
        
        Returns:
            融合后的特征向量
        """
        # TODO: 实现视频特征提取
        # 1. 提取关键帧
        # 2. 对每帧提取特征
        # 3. 特征融合
        raise NotImplementedError("视频特征提取功能待实现")

