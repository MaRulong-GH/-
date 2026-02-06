"""
训练模块
使用 Stanford Dogs Dataset 微调 ViT 模型
"""
from config import TrainingConfig
from model import DogFeatureExtractor, TripletLoss, ArcFaceLoss
from dataset import StanfordDogsDataset, TripletDataset, create_dataloaders

__all__ = [
    'TrainingConfig',
    'DogFeatureExtractor',
    'TripletLoss',
    'ArcFaceLoss',
    'StanfordDogsDataset',
    'TripletDataset',
    'create_dataloaders'
]
