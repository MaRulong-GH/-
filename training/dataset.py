"""
Stanford Dogs Dataset 数据加载器
"""
import os
import random
from PIL import Image
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
import scipy.io as sio
from typing import List, Tuple, Optional, Dict
import logging

logger = logging.getLogger(__name__)


class StanfordDogsDataset(Dataset):
    """
    Stanford Dogs Dataset
    下载地址: http://vision.stanford.edu/aditya86/ImageNetDogs/
    
    目录结构:
    - Images/: 图片目录，按品种分类
    - lists/train_list.mat: 训练集列表
    - lists/test_list.mat: 测试集列表
    """
    
    def __init__(
        self,
        root: str,
        split: str = "train",
        transform: Optional[transforms.Compose] = None,
        download: bool = False
    ):
        """
        Args:
            root: 数据集根目录
            split: 'train' 或 'test'
            transform: 图像变换
            download: 是否下载（需要手动下载）
        """
        self.root = root
        self.split = split
        self.transform = transform
        
        self.images_dir = os.path.join(root, "Images")
        self.lists_dir = os.path.join(root, "lists") if os.path.exists(os.path.join(root, "lists")) else root
        
        # 加载数据列表
        self.samples: List[Tuple[str, int]] = []
        self.classes: List[str] = []
        self.class_to_idx: Dict[str, int] = {}
        
        self._load_data()
        
        logger.info(f"Loaded {len(self.samples)} samples from {split} split")
        logger.info(f"Number of classes: {len(self.classes)}")
    
    def _load_data(self):
        """加载数据列表"""
        # 方式1: 尝试从 .mat 文件加载
        mat_file = os.path.join(self.lists_dir, f"{self.split}_list.mat")
        if os.path.exists(mat_file):
            self._load_from_mat(mat_file)
        else:
            # 方式2: 直接从目录结构加载
            self._load_from_directory()
    
    def _load_from_mat(self, mat_file: str):
        """从 .mat 文件加载数据列表"""
        try:
            data = sio.loadmat(mat_file)
            
            # 获取文件列表和标签
            if 'file_list' in data:
                file_list = data['file_list']
                labels = data.get('labels', None)
                
                # 构建类别列表
                all_classes = set()
                for f in file_list:
                    class_name = f[0][0].split('/')[0]
                    all_classes.add(class_name)
                
                self.classes = sorted(list(all_classes))
                self.class_to_idx = {c: i for i, c in enumerate(self.classes)}
                
                # 构建样本列表
                for i, f in enumerate(file_list):
                    rel_path = f[0][0]
                    class_name = rel_path.split('/')[0]
                    img_path = os.path.join(self.images_dir, rel_path)
                    
                    if os.path.exists(img_path):
                        label = self.class_to_idx[class_name]
                        self.samples.append((img_path, label))
            else:
                # 备用格式
                self._load_from_directory()
                
        except Exception as e:
            logger.warning(f"Failed to load from mat file: {e}")
            self._load_from_directory()
    
    def _load_from_directory(self):
        """直接从目录结构加载"""
        if not os.path.exists(self.images_dir):
            raise FileNotFoundError(f"Images directory not found: {self.images_dir}")
        
        # 获取所有类别目录
        class_dirs = sorted([
            d for d in os.listdir(self.images_dir)
            if os.path.isdir(os.path.join(self.images_dir, d))
        ])
        
        self.classes = class_dirs
        self.class_to_idx = {c: i for i, c in enumerate(self.classes)}
        
        # 遍历所有类别
        for class_name in class_dirs:
            class_dir = os.path.join(self.images_dir, class_name)
            class_idx = self.class_to_idx[class_name]
            
            # 获取该类别下的所有图片
            images = [
                f for f in os.listdir(class_dir)
                if f.lower().endswith(('.jpg', '.jpeg', '.png'))
            ]
            
            for img_name in images:
                img_path = os.path.join(class_dir, img_name)
                self.samples.append((img_path, class_idx))
        
        # 按比例划分训练/测试集（如果没有现成的划分）
        random.seed(42)
        random.shuffle(self.samples)
        
        split_idx = int(len(self.samples) * 0.8)
        if self.split == "train":
            self.samples = self.samples[:split_idx]
        else:
            self.samples = self.samples[split_idx:]
    
    def __len__(self) -> int:
        return len(self.samples)
    
    def __getitem__(self, idx: int) -> Tuple:
        img_path, label = self.samples[idx]
        
        # 加载图片
        image = Image.open(img_path).convert('RGB')
        
        # 应用变换
        if self.transform:
            image = self.transform(image)
        
        return image, label
    
    def get_class_name(self, idx: int) -> str:
        """获取类别名称"""
        return self.classes[idx]


class TripletDataset(Dataset):
    """
    用于 Triplet Loss 的数据集包装器
    每次返回 (anchor, positive, negative) 三元组
    """
    
    def __init__(self, base_dataset):
        self.base_dataset = base_dataset
        
        # 构建每个类别的样本索引
        self.class_indices: Dict[int, List[int]] = {}
        for idx, (_, label) in enumerate(base_dataset.samples):
            if label not in self.class_indices:
                self.class_indices[label] = []
            self.class_indices[label].append(idx)
        
        self.labels = list(self.class_indices.keys())
    
    def __len__(self) -> int:
        return len(self.base_dataset)
    
    def __getitem__(self, idx: int) -> Tuple:
        # Anchor
        anchor_img, anchor_label = self.base_dataset[idx]
        
        # Positive: 同类别的其他样本
        positive_indices = [i for i in self.class_indices[anchor_label] if i != idx]
        if positive_indices:
            positive_idx = random.choice(positive_indices)
        else:
            positive_idx = idx  # 如果只有一个样本，使用自身
        positive_img, _ = self.base_dataset[positive_idx]
        
        # Negative: 不同类别的样本
        negative_labels = [l for l in self.labels if l != anchor_label]
        negative_label = random.choice(negative_labels)
        negative_idx = random.choice(self.class_indices[negative_label])
        negative_img, _ = self.base_dataset[negative_idx]
        
        return anchor_img, positive_img, negative_img, anchor_label


def get_transforms(image_size: int = 224, is_train: bool = True, use_strong_augmentation: bool = False):
    """获取数据变换
    
    Args:
        image_size: 输出图像尺寸
        is_train: 是否为训练集
        use_strong_augmentation: 是否使用强数据增强（提升泛化能力，适合个体识别任务）
    """
    if is_train and use_strong_augmentation:
        # 强增强：适用于个体识别，模拟各种拍摄条件（光照、角度、遮挡等）
        return transforms.Compose([
            transforms.Resize((image_size + 32, image_size + 32)),
            transforms.RandomCrop(image_size),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(20),
            transforms.RandomPerspective(distortion_scale=0.2, p=0.3),  # 模拟不同角度拍摄
            transforms.ColorJitter(
                brightness=0.3,
                contrast=0.3,
                saturation=0.3,
                hue=0.15
            ),
            transforms.RandomGrayscale(p=0.05),   # 偶尔灰度化，增强鲁棒性
            transforms.GaussianBlur(kernel_size=3, sigma=(0.1, 2.0)),  # 模拟模糊照片
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            ),
            transforms.RandomErasing(p=0.2, scale=(0.02, 0.15)),  # 随机遮挡，模拟部分遮挡
        ])
    elif is_train:
        return transforms.Compose([
            transforms.Resize((image_size + 32, image_size + 32)),
            transforms.RandomCrop(image_size),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(
                brightness=0.2,
                contrast=0.2,
                saturation=0.2,
                hue=0.1
            ),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    else:
        return transforms.Compose([
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])


def create_dataloaders(
    data_root: str,
    batch_size: int = 32,
    image_size: int = 224,
    num_workers: int = 4,
    use_triplet: bool = True,
    use_gpu: bool = True,  # 是否使用 GPU，影响 pin_memory 设置
    use_strong_augmentation: bool = False,  # 是否使用强数据增强
    dataset_name: str = "stanford_dogs",  # 数据集类型
    stanford_dogs_root: Optional[str] = None  # combined 模式下的 Stanford Dogs 路径
) -> Tuple[DataLoader, DataLoader]:
    """
    创建数据加载器
    
    Args:
        data_root: 主数据集根目录
        use_gpu: 是否使用 GPU，如果为 True 则启用 pin_memory 以加速数据传输
        use_strong_augmentation: 是否使用强数据增强（提升泛化能力）
        dataset_name: 数据集类型 - "stanford_dogs", "dogfacenet", "catfacenet", "combined"
        stanford_dogs_root: combined 模式下 Stanford Dogs 的路径
    """
    import torch
    from torch.utils.data import ConcatDataset
    
    train_transform = get_transforms(image_size, is_train=True, use_strong_augmentation=use_strong_augmentation)
    test_transform = get_transforms(image_size, is_train=False)
    
    valid = ("stanford_dogs", "dogfacenet", "catfacenet", "combined")
    if dataset_name not in valid:
        raise ValueError(
            f"dataset_name={dataset_name!r} 无效，请使用 {valid}。"
            f"数据文件夹路径应设在 data_root，勿把文件夹名写成 dataset_name。"
        )

    if dataset_name in ("dogfacenet", "catfacenet"):
        from dogfacenet_dataset import DogFaceNetDataset
        train_base = DogFaceNetDataset(root=data_root, split="train", transform=train_transform)
        test_base = DogFaceNetDataset(root=data_root, split="test", transform=test_transform)
        species = "狗" if dataset_name == "dogfacenet" else "猫"
        logger.info(f"使用按文件夹个体识别数据集（{species}），{len(train_base.classes)} 个个体，root={data_root}")
    elif dataset_name == "combined":
        from dogfacenet_dataset import DogFaceNetDataset
        # 合并两个数据集
        sd_root = stanford_dogs_root or data_root
        sd_train = StanfordDogsDataset(root=sd_root, split="train", transform=train_transform)
        sd_test = StanfordDogsDataset(root=sd_root, split="test", transform=test_transform)
        dfn_train = DogFaceNetDataset(root=data_root, split="train", transform=train_transform)
        dfn_test = DogFaceNetDataset(root=data_root, split="test", transform=test_transform)
        # 对 DogFaceNet 的标签做偏移，避免与 Stanford Dogs 冲突
        offset = len(sd_train.classes)
        for i in range(len(dfn_train.samples)):
            path, label = dfn_train.samples[i]
            dfn_train.samples[i] = (path, label + offset)
        for i in range(len(dfn_test.samples)):
            path, label = dfn_test.samples[i]
            dfn_test.samples[i] = (path, label + offset)
        # 合并
        train_base = _CombinedDataset(sd_train, dfn_train, offset)
        test_base = _CombinedDataset(sd_test, dfn_test, offset)
        logger.info(f"使用合并数据集: Stanford Dogs ({len(sd_train.classes)} 品种) + DogFaceNet ({len(dfn_train.classes)} 个体)")
    else:
        # 默认: Stanford Dogs
        train_base = StanfordDogsDataset(root=data_root, split="train", transform=train_transform)
        test_base = StanfordDogsDataset(root=data_root, split="test", transform=test_transform)
        logger.info(f"使用 Stanford Dogs 数据集（品种分类），{len(train_base.classes)} 个品种")
    
    if use_triplet:
        train_dataset = TripletDataset(train_base)
    else:
        train_dataset = train_base
    
    # GPU 训练时启用 pin_memory 和非阻塞传输
    pin_memory = use_gpu and torch.cuda.is_available()
    prefetch_factor = 2 if pin_memory else None
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=pin_memory,
        drop_last=True,
        prefetch_factor=prefetch_factor,
        persistent_workers=num_workers > 0
    )
    
    test_loader = DataLoader(
        test_base,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=pin_memory,
        prefetch_factor=prefetch_factor,
        persistent_workers=num_workers > 0
    )
    
    return train_loader, test_loader


class _CombinedDataset:
    """合并两个数据集，统一 samples/classes 接口供 TripletDataset 使用"""
    def __init__(self, dataset_a, dataset_b, label_offset: int):
        self.samples = list(dataset_a.samples) + list(dataset_b.samples)
        self.classes = list(dataset_a.classes) + [f"dfn_{c}" for c in dataset_b.classes]
        self.class_to_idx = {c: i for i, c in enumerate(self.classes)}
        self.transform_a = dataset_a.transform
        self.transform_b = dataset_b.transform
        self._dataset_a = dataset_a
        self._dataset_b = dataset_b
        self._len_a = len(dataset_a)
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        img_path, label = self.samples[idx]
        image = Image.open(img_path).convert("RGB")
        # 使用对应数据集的 transform
        if idx < self._len_a:
            if self.transform_a:
                image = self.transform_a(image)
        else:
            if self.transform_b:
                image = self.transform_b(image)
        return image, label
