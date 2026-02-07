"""
狗狗特征提取模型结构（与 training/model.py 一致）
用于加载训练导出的 checkpoint，不依赖 training 包。

支持两种架构:
  1. 旧架构: ViT-Base（ReLU embedding）
  2. 新架构: ConvNeXt-Base（GELU embedding）
  根据 checkpoint 中的 config.model_name 自动判断。
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import timm
import logging

logger = logging.getLogger(__name__)


class DogFeatureExtractor(nn.Module):
    """
    狗狗特征提取模型
    自动适配 ViT-Base（旧）和 ConvNeXt-Base（新）两种架构
    """

    def __init__(
        self,
        model_name: str = "convnext_base.fb_in22k_ft_in1k",
        pretrained: bool = False,
        feature_dim: int = 1024,
        embedding_dim: int = 512,
        dropout: float = 0.3,
    ):
        super().__init__()
        self.backbone = timm.create_model(
            model_name,
            pretrained=pretrained,
            num_classes=0,
        )
        backbone_dim = self.backbone.num_features if hasattr(self.backbone, "num_features") else feature_dim

        # 必须与 training/model.py 的键名一致，否则 load_state_dict 会报 Missing key
        # ConvNeXt 训练时用 embedding_head，ViT 用 embedding（不要用别名，否则 state_dict 键名会变）
        is_convnext = "convnext" in model_name.lower()
        if is_convnext:
            # 新架构: ConvNeXt，仅 embedding_head（与 DogReIDModel 一致）
            self.embedding_head = nn.Sequential(
                nn.Linear(backbone_dim, backbone_dim),
                nn.BatchNorm1d(backbone_dim),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.Linear(backbone_dim, embedding_dim),
                nn.BatchNorm1d(embedding_dim),
            )
        else:
            # 旧架构: ViT，键名 embedding
            self.embedding = nn.Sequential(
                nn.Linear(backbone_dim, backbone_dim),
                nn.BatchNorm1d(backbone_dim),
                nn.ReLU(inplace=True),
                nn.Dropout(dropout),
                nn.Linear(backbone_dim, embedding_dim),
                nn.BatchNorm1d(embedding_dim),
            )

        self.embedding_dim = embedding_dim
        self._is_convnext = is_convnext

        logger.info(f"DogFeatureExtractor: {model_name}, backbone_dim={backbone_dim}, embedding_dim={embedding_dim}")

    def forward(self, x: torch.Tensor, normalize: bool = True) -> torch.Tensor:
        features = self.backbone(x)
        embeddings = self.embedding_head(features) if self._is_convnext else self.embedding(features)
        if normalize:
            embeddings = F.normalize(embeddings, p=2, dim=1)
        return embeddings

    def extract_features(self, x: torch.Tensor) -> torch.Tensor:
        return self.forward(x, normalize=True)
