"""
训练配置文件
"""
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class TrainingConfig:
    # 数据集配置
    dataset_name: str = "stanford_dogs"
    data_root: str = r"D:\datasets\stanford_dogs"  # 数据集根目录
    
    # 模型配置
    model_name: str = "vit_base_patch16_224"  # timm模型名
    pretrained: bool = True
    feature_dim: int = 768  # 特征维度
    embedding_dim: int = 512  # 嵌入维度（用于度量学习）
    
    # 训练配置
    batch_size: int = 32
    num_epochs: int = 50
    learning_rate: float = 1e-4
    weight_decay: float = 1e-4
    warmup_epochs: int = 5
    gradient_accumulation_steps: int = 1  # 梯度累积步数，用于模拟更大的 batch_size
    
    # 度量学习配置
    margin: float = 0.5  # Triplet Loss margin
    mining_type: str = "hard"  # hard, semi-hard, all
    
    # 数据增强
    image_size: int = 224
    use_augmentation: bool = True
    
    # 保存配置
    output_dir: str = r"D:\models\dog_vit_finetuned"
    save_every_epochs: int = 5
    
    # 设备配置
    device: str = "cuda"  # 优先使用 GPU，如果不可用会自动回退到 CPU
    num_workers: int = 4  # 数据加载进程数，GPU 训练时可适当增加
    # 注意：num_workers 建议设置为 CPU 核心数的一半，避免过多进程竞争资源
    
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
