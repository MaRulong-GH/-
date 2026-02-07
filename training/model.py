"""
宠物狗重识别模型（Pet Re-ID）

架构: ConvNeXt-Base (Encoder) + ArcFace Loss
- ConvNeXt-Base: 1024 维特征 → 512 维嵌入
- ArcFace Loss: 角度间隔损失，提升类间可分性
- 支持可选的 backbone 冻结策略（防止小数据集过拟合）
"""
import math
import torch
import torch.nn as nn
import torch.nn.functional as F
import timm
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class DogReIDModel(nn.Module):
    """
    宠物狗重识别模型
    
    Pipeline: Input Image → ConvNeXt-Base → Embedding Head → L2 Normalize → Feature Vector
    Training: Feature Vector → ArcFace Head → Cross Entropy Loss
    """

    def __init__(
        self,
        model_name: str = "convnext_base.fb_in22k_ft_in1k",
        pretrained: bool = True,
        embedding_dim: int = 512,
        dropout: float = 0.3,
        freeze_backbone: bool = False,
    ):
        """
        Args:
            model_name: timm 模型名（ConvNeXt-Base 在 ImageNet-22k 上预训练）
            pretrained: 是否使用预训练权重
            embedding_dim: 最终嵌入维度（存入向量库的维度）
            dropout: Dropout 概率
            freeze_backbone: 是否冻结 backbone（用于小数据集防过拟合）
        """
        super().__init__()

        # ConvNeXt-Base backbone
        self.backbone = timm.create_model(
            model_name,
            pretrained=pretrained,
            num_classes=0,  # 去掉分类头，只保留特征
        )

        # 获取 backbone 输出维度
        backbone_dim = self.backbone.num_features  # ConvNeXt-Base: 1024
        logger.info(f"Backbone: {model_name}, output dim: {backbone_dim}")

        # Embedding Head: backbone_dim → embedding_dim
        self.embedding_head = nn.Sequential(
            nn.Linear(backbone_dim, backbone_dim),
            nn.BatchNorm1d(backbone_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(backbone_dim, embedding_dim),
            nn.BatchNorm1d(embedding_dim),
        )

        self.backbone_dim = backbone_dim
        self.embedding_dim = embedding_dim

        # 可选：冻结 backbone
        if freeze_backbone:
            self._freeze_backbone()

        logger.info(
            f"DogReIDModel initialized: {model_name}, "
            f"backbone_dim={backbone_dim}, embedding_dim={embedding_dim}, "
            f"backbone_frozen={freeze_backbone}"
        )

    def _freeze_backbone(self):
        """冻结 backbone 参数（只训练 embedding head）"""
        for param in self.backbone.parameters():
            param.requires_grad = False
        logger.info("Backbone 已冻结，仅训练 Embedding Head")

    def unfreeze_backbone(self):
        """解冻 backbone（用于分阶段训练）"""
        for param in self.backbone.parameters():
            param.requires_grad = True
        logger.info("Backbone 已解冻，全部参数参与训练")

    def forward(self, x: torch.Tensor, normalize: bool = True) -> torch.Tensor:
        """
        前向传播 → 归一化特征向量

        Args:
            x: [B, 3, 224, 224]
            normalize: 是否 L2 归一化

        Returns:
            [B, embedding_dim] 归一化特征向量
        """
        features = self.backbone(x)               # [B, backbone_dim]
        embeddings = self.embedding_head(features) # [B, embedding_dim]
        if normalize:
            embeddings = F.normalize(embeddings, p=2, dim=1)
        return embeddings

    def extract_features(self, x: torch.Tensor) -> torch.Tensor:
        """推理时提取特征"""
        return self.forward(x, normalize=True)

    @classmethod
    def load_from_checkpoint(cls, checkpoint_path: str, device: str = "cuda"):
        """从 checkpoint 加载模型"""
        checkpoint = torch.load(checkpoint_path, map_location=device)
        config = checkpoint.get("config", {})

        model = cls(
            model_name=config.get("model_name", "convnext_base.fb_in22k_ft_in1k"),
            pretrained=False,
            embedding_dim=config.get("embedding_dim", 512),
        )
        model.load_state_dict(checkpoint["model_state_dict"])
        model.to(device)
        model.eval()
        logger.info(f"Loaded DogReIDModel from {checkpoint_path}")
        return model


class ArcFaceHead(nn.Module):
    """
    ArcFace (Additive Angular Margin Loss)
    
    论文: ArcFace: Additive Angular Margin Loss for Deep Face Recognition
    核心思想: 在特征和权重的夹角上添加角度间隔 m，增大类间距离
    
    训练时使用，推理时不需要（只用 DogReIDModel 提取特征）
    """

    def __init__(
        self,
        embedding_dim: int = 512,
        num_classes: int = 1000,
        scale: float = 30.0,
        margin: float = 0.5,
        easy_margin: bool = False,
    ):
        """
        Args:
            embedding_dim: 输入特征维度
            num_classes: 类别数（个体数）
            scale: 缩放因子 s（控制 softmax 温度）
            margin: 角度间隔 m（弧度）
            easy_margin: 是否使用 easy margin（更平滑）
        """
        super().__init__()
        self.scale = scale
        self.margin = margin
        self.easy_margin = easy_margin

        # 分类权重 W: [num_classes, embedding_dim]
        self.weight = nn.Parameter(torch.FloatTensor(num_classes, embedding_dim))
        nn.init.xavier_uniform_(self.weight)

        # 预计算常量
        self.cos_m = math.cos(margin)
        self.sin_m = math.sin(margin)
        self.th = math.cos(math.pi - margin)  # threshold
        self.mm = math.sin(math.pi - margin) * margin

    def forward(self, embeddings: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
        """
        Args:
            embeddings: [B, embedding_dim] L2 归一化的特征
            labels: [B] 类别标签

        Returns:
            logits: [B, num_classes] 缩放后的 logits（用于 CrossEntropyLoss）
        """
        # 归一化权重和特征
        weight_norm = F.normalize(self.weight, p=2, dim=1)
        embeddings_norm = F.normalize(embeddings, p=2, dim=1)

        # cos(theta) = W^T * x
        cosine = F.linear(embeddings_norm, weight_norm)
        # sin(theta)
        sine = torch.sqrt(1.0 - torch.clamp(cosine * cosine, 0, 1))

        # cos(theta + m) = cos(theta)*cos(m) - sin(theta)*sin(m)
        phi = cosine * self.cos_m - sine * self.sin_m

        if self.easy_margin:
            phi = torch.where(cosine > 0, phi, cosine)
        else:
            phi = torch.where(cosine > self.th, phi, cosine - self.mm)

        # 只对 ground truth 类别施加 margin
        one_hot = F.one_hot(labels, num_classes=self.weight.size(0)).float()
        logits = (one_hot * phi) + ((1.0 - one_hot) * cosine)
        logits *= self.scale

        return logits


class ArcFaceLoss(nn.Module):
    """ArcFace Loss = ArcFaceHead + CrossEntropyLoss"""

    def __init__(
        self,
        embedding_dim: int = 512,
        num_classes: int = 1000,
        scale: float = 30.0,
        margin: float = 0.5,
        label_smoothing: float = 0.0,
    ):
        super().__init__()
        self.arcface_head = ArcFaceHead(
            embedding_dim=embedding_dim,
            num_classes=num_classes,
            scale=scale,
            margin=margin,
        )
        self.ce_loss = nn.CrossEntropyLoss(label_smoothing=label_smoothing)

    def forward(self, embeddings: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
        logits = self.arcface_head(embeddings, labels)
        return self.ce_loss(logits, labels)


# ========== 保留旧接口兼容性 ==========

class DogFeatureExtractor(DogReIDModel):
    """兼容旧代码的别名"""
    def __init__(self, model_name="convnext_base.fb_in22k_ft_in1k", pretrained=True,
                 feature_dim=1024, embedding_dim=512, dropout=0.3):
        super().__init__(
            model_name=model_name,
            pretrained=pretrained,
            embedding_dim=embedding_dim,
            dropout=dropout,
        )


class TripletLoss(nn.Module):
    """保留 Triplet Loss（可选使用）"""
    def __init__(self, margin: float = 0.5):
        super().__init__()
        self.margin = margin

    def forward(self, anchor, positive, negative):
        dist_pos = F.pairwise_distance(anchor, positive, p=2)
        dist_neg = F.pairwise_distance(anchor, negative, p=2)
        return F.relu(dist_pos - dist_neg + self.margin).mean()


class CombinedLoss(nn.Module):
    """Triplet + ArcFace 组合损失"""
    def __init__(self, embedding_dim, num_classes, triplet_margin=0.3,
                 arcface_margin=0.5, arcface_scale=30.0,
                 triplet_weight=0.3, arcface_weight=0.7,
                 label_smoothing=0.0):
        super().__init__()
        self.triplet_loss = TripletLoss(margin=triplet_margin)
        self.arcface_loss = ArcFaceLoss(
            embedding_dim=embedding_dim, num_classes=num_classes,
            scale=arcface_scale, margin=arcface_margin,
            label_smoothing=label_smoothing,
        )
        self.triplet_weight = triplet_weight
        self.arcface_weight = arcface_weight

    def forward(self, anchor, positive, negative, labels):
        t_loss = self.triplet_loss(anchor, positive, negative)
        a_loss = self.arcface_loss(anchor, labels)
        return self.triplet_weight * t_loss + self.arcface_weight * a_loss
