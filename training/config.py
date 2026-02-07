"""
训练配置文件
"""
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class TrainingConfig:
    # 数据集配置
    #stanford_dogs的配置
    # dataset_name: str = "stanford_dogs"
    # data_root: str = r"D:\datasets\stanford_dogs"  # 数据集根目录
    # 可选: "stanford_dogs", "dogfacenet", "combined"（两个数据集合并训练）
    #dogfacenet的配置
    dataset_name: str = "dogfacenet"
    data_root: str = r"D:\datasets\dogfacenet"  # DogFaceNet 数据集根目录
    # Stanford Dogs 数据集路径（dataset_name="combined" 时需要）
    # stanford_dogs_root: str = r"D:\datasets\stanford_dogs"
    
    # 模型配置
    model_name: str = "vit_base_patch16_224"  # timm模型名
    pretrained: bool = True
    feature_dim: int = 768  # 特征维度
    embedding_dim: int = 512  # 嵌入维度（用于度量学习）
    
    # 训练配置
    batch_size: int = 32
    num_epochs: int = 50
    learning_rate: float = 2e-5        # 第三轮：降低学习率，减缓过拟合
    weight_decay: float = 5e-4         # 加大正则化，抑制过拟合
    warmup_epochs: int = 3             # 缩短 warmup，让模型尽早稳定学习
    gradient_accumulation_steps: int = 1
    label_smoothing: float = 0.1       # 标签平滑，减缓过拟合
    
    # 度量学习配置
    margin: float = 0.3               # 降低 margin，让模型更稳定地学习细粒度差异
    mining_type: str = "semi-hard"     # 改为 semi-hard mining，比 hard 更稳定
    
    # 数据增强（第三轮加强增强，提升泛化能力）
    image_size: int = 224
    use_augmentation: bool = True
    use_strong_augmentation: bool = True  # 启用更强的数据增强
    
    # 保存配置
    # output_dir: str = r"D:\models\dog_vit_finetuned3"
    output_dir: str = r"D:\models\dog_vit_dogfacenet"
    save_every_epochs: int = 5
    # 从之前最佳 checkpoint 继续训练（基于已有微调模型）
    resume_from: Optional[str] = r"D:/models/dog_vit_finetuned/checkpoint_epoch_1.pth"
    
    # 设备配置
    device: str = "cuda"
    num_workers: int = 4
    
    # 日志配置
    log_every_steps: int = 50
    eval_every_epochs: int = 1
    
    # 早停：验证 Recall@1 连续多少 epoch 不提升则停止
    early_stop_patience: int = 10


# 数据集路径配置
STANFORD_DOGS_STRUCTURE = """
Stanford Dogs Dataset 目录结构:
{data_root}/
├── Images/
│   ├── n02085620-Chihuahua/
│   │   ├── n02085620_10074.jpg
│   │   └── ...
│   ├── n02085782-Japanese_spaniel/
│   └── ...
├── Annotation/
│   └── ...
├── lists/
│   ├── train_list.mat
│   ├── test_list.mat
│   └── ...
└── file_list.mat
"""
