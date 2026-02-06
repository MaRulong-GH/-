"""
使用微调模型的特征提取器
替换原有的 feature_extractor.py
"""
import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import numpy as np
from io import BytesIO
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class FinetunedFeatureExtractor:
    """
    使用微调后的狗狗特征提取模型
    """
    
    def __init__(
        self,
        model_path: str = r"D:\models\dog_vit_finetuned\dog_feature_extractor.pth",
        device: str = "cuda",
        feature_dim: int = 512  # 微调后的嵌入维度
    ):
        """
        Args:
            model_path: 微调模型路径
            device: 设备 (cuda/cpu)
            feature_dim: 特征维度
        """
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        self.feature_dim = feature_dim
        self.model = self._load_model(model_path)
        self.transform = self._get_transform()
        
        logger.info(f"微调特征提取器初始化完成，设备: {self.device}, 特征维度: {feature_dim}")
    
    def _load_model(self, model_path: str):
        """加载微调模型"""
        from model import DogFeatureExtractor
        
        if not os.path.exists(model_path):
            logger.warning(f"微调模型不存在: {model_path}，使用预训练模型")
            # 回退到预训练模型
            return self._load_pretrained_model()
        
        try:
            checkpoint = torch.load(model_path, map_location=self.device)
            config = checkpoint.get('config', {})
            
            model = DogFeatureExtractor(
                model_name=config.get('model_name', 'vit_base_patch16_224'),
                pretrained=False,
                embedding_dim=config.get('embedding_dim', 512)
            )
            model.load_state_dict(checkpoint['model_state_dict'])
            model.to(self.device)
            model.eval()
            
            self.feature_dim = config.get('embedding_dim', 512)
            
            logger.info(f"成功加载微调模型: {model_path}")
            return model
            
        except Exception as e:
            logger.error(f"加载微调模型失败: {e}")
            return self._load_pretrained_model()
    
    def _load_pretrained_model(self):
        """加载预训练模型（回退方案）"""
        try:
            from transformers import ViTModel, ViTImageProcessor
            
            model_path = r"D:\models\vit-base-patch16-224"
            logger.info(f"回退到预训练模型: {model_path}")
            
            self.processor = ViTImageProcessor.from_pretrained(model_path)
            model = ViTModel.from_pretrained(model_path)
            model.eval()
            model.to(self.device)
            
            self.feature_dim = 768
            self.use_pretrained = True
            
            return model
        except Exception as e:
            logger.error(f"加载预训练模型也失败: {e}")
            raise
    
    def _get_transform(self):
        """获取图像预处理"""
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
        从图片提取特征
        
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
            
            # 预处理
            image_tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            # 特征提取
            with torch.no_grad():
                if hasattr(self, 'use_pretrained') and self.use_pretrained:
                    # 使用预训练模型的方式
                    if hasattr(self, 'processor') and self.processor:
                        inputs = self.processor(images=image, return_tensors="pt")
                        image_tensor = inputs['pixel_values'].to(self.device)
                    
                    outputs = self.model(image_tensor)
                    features = outputs.last_hidden_state[:, 0, :].squeeze()
                else:
                    # 使用微调模型
                    features = self.model.extract_features(image_tensor).squeeze()
                
                # L2 归一化
                features = F.normalize(features, p=2, dim=0)
            
            # 转换为 numpy
            features_np = features.cpu().numpy()
            
            return features_np
            
        except Exception as e:
            logger.error(f"特征提取失败: {e}")
            raise
    
    async def extract_from_video(self, video_bytes: bytes) -> np.ndarray:
        """从视频提取特征（提取关键帧后融合）"""
        raise NotImplementedError("视频特征提取功能待实现")


# 用于替换原有 FeatureExtractor 的兼容接口
class FeatureExtractor(FinetunedFeatureExtractor):
    """兼容原有接口的特征提取器"""
    
    def __init__(self):
        # 检查是否存在微调模型
        finetuned_path = r"D:\models\dog_vit_finetuned\dog_feature_extractor.pth"
        
        if os.path.exists(finetuned_path):
            logger.info("检测到微调模型，使用微调模型进行特征提取")
            super().__init__(model_path=finetuned_path)
        else:
            logger.info("未检测到微调模型，使用预训练模型")
            super().__init__(model_path="")  # 会回退到预训练模型
