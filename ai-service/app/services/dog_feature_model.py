"""
狗狗特征提取模型结构（与 training/model.py 中 DogFeatureExtractor 一致）
用于加载训练导出的 checkpoint，不依赖 training 包。
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import timm
import logging

logger = logging.getLogger(__name__)


class DogFeatureExtractor(nn.Module):
    """
    基于 ViT 的狗狗特征提取模型（与训练时结构一致）
    用于加载 checkpoint_epoch_1.pth / dog_feature_extractor.pth
    """

    def __init__(
        self,
        model_name: str = "vit_base_patch16_224",
        pretrained: bool = False,
        feature_dim: int = 768,
        embedding_dim: int = 512,
        dropout: float = 0.1,
    ):
        super().__init__()
        self.backbone = timm.create_model(
            model_name,
            pretrained=pretrained,
            num_classes=0,
        )
        if hasattr(self.backbone, "num_features"):
            backbone_dim = self.backbone.num_features
        else:
            backbone_dim = feature_dim

        self.embedding = nn.Sequential(
            nn.Linear(backbone_dim, backbone_dim),
            nn.BatchNorm1d(backbone_dim),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Linear(backbone_dim, embedding_dim),
            nn.BatchNorm1d(embedding_dim),
        )
        self.embedding_dim = embedding_dim

    def forward(self, x: torch.Tensor, normalize: bool = True) -> torch.Tensor:
        features = self.backbone(x)
        embeddings = self.embedding(features)
        if normalize:
            embeddings = F.normalize(embeddings, p=2, dim=1)
        return embeddings

    def extract_features(self, x: torch.Tensor) -> torch.Tensor:
        return self.forward(x, normalize=True)
