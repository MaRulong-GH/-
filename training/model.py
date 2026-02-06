"""
用于度量学习的 ViT 模型
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import timm
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class DogFeatureExtractor(nn.Module):
    """
    基于 ViT 的狗狗特征提取模型
    使用度量学习进行训练，输出归一化的特征向量
    """
    
    def __init__(
        self,
        model_name: str = "vit_base_patch16_224",
        pretrained: bool = True,
        feature_dim: int = 768,
        embedding_dim: int = 512,
        dropout: float = 0.1
    ):
        """
        Args:
            model_name: timm 模型名称
            pretrained: 是否使用预训练权重
            feature_dim: backbone 输出维度
            embedding_dim: 最终嵌入维度
            dropout: Dropout 概率
        """
        super().__init__()
        
        # 加载预训练的 ViT backbone
        self.backbone = timm.create_model(
            model_name,
            pretrained=pretrained,
            num_classes=0  # 移除分类头，只保留特征提取部分
        )
        
        # 获取 backbone 输出维度
        if hasattr(self.backbone, 'num_features'):
            backbone_dim = self.backbone.num_features
        else:
            backbone_dim = feature_dim
        
        logger.info(f"Backbone output dimension: {backbone_dim}")
        
        # 嵌入层：将特征映射到嵌入空间
        self.embedding = nn.Sequential(
            nn.Linear(backbone_dim, backbone_dim),
            nn.BatchNorm1d(backbone_dim),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Linear(backbone_dim, embedding_dim),
            nn.BatchNorm1d(embedding_dim)
        )
        
        self.embedding_dim = embedding_dim
        
        logger.info(f"Model initialized: {model_name}, embedding_dim={embedding_dim}")
    
    def forward(self, x: torch.Tensor, normalize: bool = True) -> torch.Tensor:
        """
        前向传播
        
        Args:
            x: 输入图像 [B, C, H, W]
            normalize: 是否 L2 归一化
        
        Returns:
            特征向量 [B, embedding_dim]
        """
        # 提取 backbone 特征
        features = self.backbone(x)
        
        # 映射到嵌入空间
        embeddings = self.embedding(features)
        
        # L2 归一化
        if normalize:
            embeddings = F.normalize(embeddings, p=2, dim=1)
        
        return embeddings
    
    def extract_features(self, x: torch.Tensor) -> torch.Tensor:
        """提取特征（用于推理）"""
        return self.forward(x, normalize=True)
    
    @classmethod
    def load_from_checkpoint(cls, checkpoint_path: str, device: str = "cuda"):
        """从检查点加载模型"""
        checkpoint = torch.load(checkpoint_path, map_location=device)
        
        # 获取模型配置
        config = checkpoint.get('config', {})
        model_name = config.get('model_name', 'vit_base_patch16_224')
        embedding_dim = config.get('embedding_dim', 512)
        
        # 创建模型
        model = cls(
            model_name=model_name,
            pretrained=False,  # 不需要预训练权重，使用检查点
            embedding_dim=embedding_dim
        )
        
        # 加载权重
        model.load_state_dict(checkpoint['model_state_dict'])
        model.to(device)
        model.eval()
        
        logger.info(f"Loaded model from {checkpoint_path}")
        return model


class TripletLoss(nn.Module):
    """
    Triplet Loss with hard mining
    """
    
    def __init__(self, margin: float = 0.5):
        super().__init__()
        self.margin = margin
    
    def forward(
        self,
        anchor: torch.Tensor,
        positive: torch.Tensor,
        negative: torch.Tensor
    ) -> torch.Tensor:
        """
        计算 Triplet Loss
        
        Args:
            anchor: anchor 特征 [B, D]
            positive: positive 特征 [B, D]
            negative: negative 特征 [B, D]
        
        Returns:
            loss 标量
        """
        # 计算距离
        distance_positive = F.pairwise_distance(anchor, positive, p=2)
        distance_negative = F.pairwise_distance(anchor, negative, p=2)
        
        # Triplet loss
        losses = F.relu(distance_positive - distance_negative + self.margin)
        
        return losses.mean()


class ArcFaceLoss(nn.Module):
    """
    ArcFace Loss - 另一种有效的度量学习损失
    适用于大规模分类任务
    """
    
    def __init__(
        self,
        embedding_dim: int,
        num_classes: int,
        margin: float = 0.5,
        scale: float = 64.0
    ):
        super().__init__()
        self.embedding_dim = embedding_dim
        self.num_classes = num_classes
        self.margin = margin
        self.scale = scale
        
        # 类别权重
        self.weight = nn.Parameter(torch.FloatTensor(num_classes, embedding_dim))
        nn.init.xavier_uniform_(self.weight)
    
    def forward(
        self,
        embeddings: torch.Tensor,
        labels: torch.Tensor
    ) -> torch.Tensor:
        """
        计算 ArcFace Loss
        
        Args:
            embeddings: 特征向量 [B, D]
            labels: 标签 [B]
        
        Returns:
            loss 标量
        """
        # 归一化权重和特征
        weight_norm = F.normalize(self.weight, p=2, dim=1)
        embeddings_norm = F.normalize(embeddings, p=2, dim=1)
        
        # 计算 cosine similarity
        cosine = F.linear(embeddings_norm, weight_norm)
        
        # 添加 margin
        theta = torch.acos(torch.clamp(cosine, -1.0 + 1e-7, 1.0 - 1e-7))
        target_logits = torch.cos(theta + self.margin)
        
        # 只对正确类别添加 margin
        one_hot = F.one_hot(labels, num_classes=self.num_classes).float()
        output = cosine * (1 - one_hot) + target_logits * one_hot
        output *= self.scale
        
        return F.cross_entropy(output, labels)


class CombinedLoss(nn.Module):
    """
    组合损失：Triplet Loss + ArcFace Loss
    """
    
    def __init__(
        self,
        embedding_dim: int,
        num_classes: int,
        triplet_margin: float = 0.5,
        arcface_margin: float = 0.5,
        triplet_weight: float = 1.0,
        arcface_weight: float = 1.0
    ):
        super().__init__()
        self.triplet_loss = TripletLoss(margin=triplet_margin)
        self.arcface_loss = ArcFaceLoss(
            embedding_dim=embedding_dim,
            num_classes=num_classes,
            margin=arcface_margin
        )
        self.triplet_weight = triplet_weight
        self.arcface_weight = arcface_weight
    
    def forward(
        self,
        anchor: torch.Tensor,
        positive: torch.Tensor,
        negative: torch.Tensor,
        labels: torch.Tensor
    ) -> torch.Tensor:
        """计算组合损失"""
        triplet = self.triplet_loss(anchor, positive, negative)
        arcface = self.arcface_loss(anchor, labels)
        
        return self.triplet_weight * triplet + self.arcface_weight * arcface
