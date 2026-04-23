"""
猫个体识别示例配置（新任务：不续狗 ckpt；ConvNeXt 仍可用 pretrained=True 加载 ImageNet 骨干）。

用法：复制本文件为 cat_config.py（去掉文件名中的 _example），并在 training/config.py 中改为
`from cat_config import TrainingConfig`。
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class TrainingConfig:
    # ==================== 数据集配置 ====================
    dataset_name: str = "catfacenet"
    data_root: str = r"D:\datasets\cat_individuals_dataset"
    stanford_dogs_root: str = r"D:\datasets\stanford_dogs"

    # ==================== 模型配置 ====================
    model_name: str = "convnext_base.fb_in22k_ft_in1k"
    pretrained: bool = True
    feature_dim: int = 1024
    embedding_dim: int = 512
    dropout: float = 0.3

    # ==================== 损失函数 ====================
    loss_type: str = "arcface"
    arcface_scale: float = 30.0
    arcface_margin: float = 0.5
    label_smoothing: float = 0.1
    triplet_margin: float = 0.3
    triplet_weight: float = 0.3
    arcface_weight: float = 0.7

    # ==================== 训练 ====================
    batch_size: int = 32
    num_epochs: int = 50
    learning_rate: float = 2e-4
    weight_decay: float = 5e-2
    warmup_epochs: int = 5
    gradient_accumulation_steps: int = 1

    freeze_backbone: bool = True
    unfreeze_epoch: int = 5

    # ==================== YOLOv8 ====================
    use_detection: bool = False
    yolo_model: str = "yolov8m.pt"
    yolo_confidence: float = 0.3
    detection_padding: float = 0.1

    # ==================== 数据增强 ====================
    image_size: int = 224
    use_augmentation: bool = True
    use_strong_augmentation: bool = True

    # ==================== 保存 ====================
    output_dir: str = r"D:\models\cat_convnext_arcface_kaggle"
    save_every_epochs: int = 5
    resume_from: Optional[str] = None

    device: str = "cuda"
    num_workers: int = 4

    log_every_steps: int = 50
    eval_every_epochs: int = 1

    early_stop_patience: int = 10
