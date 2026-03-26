"""
训练配置文件

新架构: YOLOv8 检测 + ConvNeXt-Base + ArcFace Loss
"""
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class TrainingConfig:
    # ==================== 数据集配置 ====================
    # 可选: "stanford_dogs", "dogfacenet", "combined"（勿填文件夹名如 train）
    dataset_name: str = "dogfacenet"
    data_root: str = r"D:\datasets\train"
    stanford_dogs_root: str = r"D:\datasets\stanford_dogs"

    # ==================== 模型配置（新架构） ====================
    # ConvNeXt-Base: 比 ViT 更适合细粒度识别，1024 维输出
    model_name: str = "convnext_base.fb_in22k_ft_in1k"
    pretrained: bool = True
    feature_dim: int = 1024       # ConvNeXt-Base backbone 输出维度
    embedding_dim: int = 512      # 最终嵌入维度（存入向量库）
    dropout: float = 0.3          # Embedding Head dropout

    # ==================== 损失函数配置 ====================
    # 可选: "arcface", "triplet", "combined"
    loss_type: str = "arcface"
    # ArcFace 参数
    arcface_scale: float = 30.0   # 缩放因子 s
    arcface_margin: float = 0.5   # 角度间隔 m（弧度）
    label_smoothing: float = 0.1  # 标签平滑
    # Triplet 参数（loss_type="triplet" 或 "combined" 时使用）
    triplet_margin: float = 0.3
    # Combined 损失权重
    triplet_weight: float = 0.3
    arcface_weight: float = 0.7

    # ==================== 训练配置 ====================
    batch_size: int = 32
    num_epochs: int = 50
    learning_rate: float = 2e-4        # ConvNeXt 推荐较高初始学习率
    weight_decay: float = 5e-2         # ConvNeXt 官方推荐 0.05
    warmup_epochs: int = 5
    gradient_accumulation_steps: int = 1

    # Backbone 冻结策略（防止小数据集过拟合）
    freeze_backbone: bool = True       # 前 N 个 epoch 冻结 backbone
    unfreeze_epoch: int = 5            # 第 N 个 epoch 解冻 backbone

    # ==================== YOLOv8 检测配置 ====================
    use_detection: bool = False         # 训练时是否使用检测裁剪（建议先离线预处理）
    yolo_model: str = "yolov8m.pt"     # YOLOv8 模型（n/s/m/l/x）
    yolo_confidence: float = 0.3       # 检测置信度
    detection_padding: float = 0.1     # 裁剪 padding

    # ==================== 数据增强 ====================
    image_size: int = 224
    use_augmentation: bool = True
    use_strong_augmentation: bool = True

    # ==================== 保存配置 ====================
    output_dir: str = r"D:\models\train"
    save_every_epochs: int = 5
    resume_from: Optional[str] = r"D:\models\dog_convnext_arcface\checkpoint_epoch_25.pth"  # 从头训练 ConvNeXt（不从旧 ViT checkpoint 恢复）

    # ==================== 设备配置 ====================
    device: str = "cuda"
    num_workers: int = 4

    # ==================== 日志配置 ====================
    log_every_steps: int = 50
    eval_every_epochs: int = 1

    # ==================== 早停 ====================
    early_stop_patience: int = 10
