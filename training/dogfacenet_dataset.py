"""
DogFaceNet Dataset 数据加载器
用于狗狗个体识别（区分不同个体，而非品种）

数据集来源: https://github.com/GuillaumeMougeot/DogFaceNet/releases
数据集特点:
  - 1,393 个个体（每个个体是一只狗）
  - 8,363 张图片（每只狗至少 2 张）
  - 图片尺寸: 224x224x3 JPG
  - 按个体分文件夹（文件夹名 = 个体 ID）

目录结构:
  D:\datasets\dogfacenet\
  ├── 0001\
  │   ├── 001.jpg
  │   ├── 002.jpg
  │   └── ...
  ├── 0002\
  │   ├── 001.jpg
  │   └── ...
  ├── ...
  ├── classes_train.txt  (可选，训练集类别列表)
  └── classes_test.txt   (可选，测试集类别列表)
"""
import os
import random
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms
from typing import List, Tuple, Optional, Dict
import logging

logger = logging.getLogger(__name__)


class DogFaceNetDataset(Dataset):
    """
    DogFaceNet Dataset —— 按个体识别标注
    每个文件夹代表一只狗（个体），文件夹内是该狗的多张照片
    """

    def __init__(
        self,
        root: str,
        split: str = "train",
        transform: Optional[transforms.Compose] = None,
        train_ratio: float = 0.8,
        min_samples_per_class: int = 2,  # 每个个体至少要有 N 张照片才参与训练
    ):
        """
        Args:
            root: 数据集根目录（包含各个体文件夹）
            split: 'train' 或 'test'
            transform: 图像变换
            train_ratio: 训练集/测试集划分比例（仅在无 classes_train.txt 时使用）
            min_samples_per_class: 每个类别最少图片数（少于此数的个体会被跳过）
        """
        self.root = root
        self.split = split
        self.transform = transform

        self.samples: List[Tuple[str, int]] = []
        self.classes: List[str] = []
        self.class_to_idx: Dict[str, int] = {}

        self._load_data(train_ratio, min_samples_per_class)

        logger.info(f"[DogFaceNet] Loaded {len(self.samples)} samples from {split} split")
        logger.info(f"[DogFaceNet] Number of individuals: {len(self.classes)}")

    def _load_data(self, train_ratio: float, min_samples: int):
        """加载数据：优先使用 classes_train/test.txt，否则按比例划分"""
        train_classes_file = os.path.join(self.root, "classes_train.txt")
        test_classes_file = os.path.join(self.root, "classes_test.txt")

        if os.path.exists(train_classes_file) and os.path.exists(test_classes_file):
            self._load_with_split_files(train_classes_file, test_classes_file, min_samples)
        else:
            self._load_with_ratio(train_ratio, min_samples)

    def _load_with_split_files(self, train_file: str, test_file: str, min_samples: int):
        """使用 classes_train.txt / classes_test.txt 划分"""
        with open(train_file, "r") as f:
            train_classes = [line.strip() for line in f if line.strip()]
        with open(test_file, "r") as f:
            test_classes = [line.strip() for line in f if line.strip()]

        target_classes = train_classes if self.split == "train" else test_classes
        self._build_samples(target_classes, min_samples)

    def _load_with_ratio(self, train_ratio: float, min_samples: int):
        """按比例划分训练集/测试集（按个体划分，不是按图片）"""
        all_dirs = sorted([
            d for d in os.listdir(self.root)
            if os.path.isdir(os.path.join(self.root, d))
        ])

        random.seed(42)
        random.shuffle(all_dirs)

        split_idx = int(len(all_dirs) * train_ratio)
        if self.split == "train":
            target_classes = all_dirs[:split_idx]
        else:
            target_classes = all_dirs[split_idx:]

        self._build_samples(target_classes, min_samples)

    def _build_samples(self, target_classes: List[str], min_samples: int):
        """从目标类别构建样本列表"""
        valid_classes = []
        all_samples = []

        for class_name in sorted(target_classes):
            class_dir = os.path.join(self.root, class_name)
            if not os.path.isdir(class_dir):
                continue

            images = [
                f for f in os.listdir(class_dir)
                if f.lower().endswith(('.jpg', '.jpeg', '.png'))
            ]

            if len(images) < min_samples:
                continue

            valid_classes.append(class_name)

        self.classes = valid_classes
        self.class_to_idx = {c: i for i, c in enumerate(self.classes)}

        for class_name in self.classes:
            class_dir = os.path.join(self.root, class_name)
            class_idx = self.class_to_idx[class_name]

            images = [
                f for f in os.listdir(class_dir)
                if f.lower().endswith(('.jpg', '.jpeg', '.png'))
            ]

            for img_name in images:
                img_path = os.path.join(class_dir, img_name)
                self.samples.append((img_path, class_idx))

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple:
        img_path, label = self.samples[idx]
        image = Image.open(img_path).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image, label

    def get_class_name(self, idx: int) -> str:
        """获取个体名称"""
        return self.classes[idx]
