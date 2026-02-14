# 狗狗特征提取模型训练指南

## 概述

本模块提供使用 **Stanford Dogs Dataset** 微调 **Vision Transformer (ViT)** 模型的完整流程，通过度量学习提高狗狗识别的准确性。

## 为什么需要微调？

当前使用的 `vit-base-patch16-224` 是在 ImageNet 上预训练的通用模型，对于狗狗识别任务存在以下问题：

1. **特征不够区分性**：通用模型提取的特征对于区分不同的狗狗不够敏感
2. **相似度阈值难以设定**：由于特征分布不够紧凑，相似度阈值调整困难
3. **召回率低**：相同狗狗的匹配可能被误判

通过在狗狗数据集上使用度量学习（Triplet Loss）进行微调，可以：

- 让**相似狗狗**的特征向量更接近
- 让**不同狗狗**的特征向量更远离
- 提高匹配的准确性和召回率

## 环境准备

### 1. GPU 要求（强烈推荐）

**训练强烈建议使用 GPU**，CPU 训练速度会非常慢（可能需要数天）。

**推荐配置**：
- **最低**: NVIDIA GPU with 6GB VRAM (如 RTX 3060, 集成显卡)
  - 需要配合梯度累积使用
  - 详见 [6GB 显存配置指南](GPU_CONFIG_6GB.md)
- **推荐**: NVIDIA GPU with 12GB+ VRAM (如 RTX 3070, RTX 4060 Ti)
- **最佳**: NVIDIA GPU with 24GB+ VRAM (如 RTX 3090, RTX 4090, A6000)

**CUDA 要求**：
- CUDA 11.8+ 或 12.1+
- cuDNN 8.0+

**检查 GPU**：
```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
if torch.cuda.is_available():
    print(f"GPU name: {torch.cuda.get_device_name(0)}")
    print(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
```

### 2. 安装依赖

```bash
cd ai-service
pip install -r requirements.txt

#配置清华源
-i https://pypi.tuna.tsinghua.edu.cn/simple
# 额外安装训练依赖（scipy 和 tqdm 已在 requirements.txt 中）
# tensorboard 是可选的，用于训练可视化（如需要可单独安装）
# pip install tensorboard
```

### 2. 下载 Stanford Dogs Dataset

**下载地址**: http://vision.stanford.edu/aditya86/ImageNetDogs/

需要下载以下文件：
- `images.tar` - 图片数据（约 750MB）
- `annotation.tar` - 标注数据
- `lists.tar` - 训练/测试划分

```bash
# 创建数据集目录
mkdir -p D:\datasets\stanford_dogs

# 解压数据集
tar -xvf images.tar -C D:\datasets\stanford_dogs
tar -xvf annotation.tar -C D:\datasets\stanford_dogs
tar -xvf lists.tar -C D:\datasets\stanford_dogs
```

解压后的目录结构：

```
D:\datasets\stanford_dogs\
├── Images\
│   ├── n02085620-Chihuahua\
│   │   ├── n02085620_10074.jpg
│   │   └── ...
│   ├── n02085782-Japanese_spaniel\
│   └── ... (共120个品种)
├── Annotation\
│   └── ...
└── lists\
    ├── train_list.mat
    ├── test_list.mat
    └── file_list.mat
```

## 开始训练

### 方式一：使用默认配置

```bash
cd ai-service
python -m training.train
```

### 方式二：自定义参数

```bash
python -m training.train \
    --data_root D:\datasets\stanford_dogs \
    --output_dir D:\models\dog_vit_finetuned \
    --batch_size 32 \
    --num_epochs 50 \
    --learning_rate 1e-4 \
    --device cuda  # 优先使用 GPU（默认），使用 --device cpu 强制使用 CPU
```

**注意**：
- `--batch_size` 会根据 GPU 显存自动调整
- `--device cuda` 是默认值，如果 CUDA 不可用会自动回退到 CPU
- 使用 `--device cpu` 可以强制使用 CPU（不推荐，速度很慢）

### 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--data_root` | `D:\datasets\stanford_dogs` | 数据集路径 |
| `--output_dir` | `D:\models\dog_vit_finetuned` | 模型输出目录 |
| `--batch_size` | 32 | 批次大小（根据显存调整） |
| `--num_epochs` | 50 | 训练轮数 |
| `--learning_rate` | 1e-4 | 学习率 |
| `--resume` | None | 从检查点恢复训练 |

### 训练配置

在 `training/config.py` 中可以修改更多参数：

```python
@dataclass
class TrainingConfig:
    # 模型配置
    model_name: str = "vit_base_patch16_224"
    embedding_dim: int = 512  # 嵌入维度
    
    # 度量学习配置
    margin: float = 0.5  # Triplet Loss margin
    
    # 训练配置
    warmup_epochs: int = 5  # 学习率预热
    weight_decay: float = 1e-4
```

## 训练输出

训练完成后，在 `output_dir` 目录下会生成：

```
D:\models\dog_vit_finetuned\
├── checkpoint_epoch_5.pth      # 定期保存的检查点
├── checkpoint_epoch_10.pth
├── ...
├── best_model.pth              # 最佳模型
├── dog_feature_extractor.pth   # 用于推理的模型
└── huggingface\                # Hugging Face 格式（可选）
```

## 使用微调模型

### 方式一：替换原有特征提取器

将 `training/feature_extractor_finetuned.py` 的内容替换到 `app/services/feature_extractor.py`：

```python
# 在 feature_extractor.py 中
from training.feature_extractor_finetuned import FeatureExtractor
```

### 方式二：手动加载模型

```python
from training.model import DogFeatureExtractor

# 加载微调模型
model = DogFeatureExtractor.load_from_checkpoint(
    "D:/models/dog_vit_finetuned/dog_feature_extractor.pth",
    device="cuda"
)

# 提取特征
features = model.extract_features(image_tensor)
```

## 评估指标

训练过程中会计算以下指标：

- **Recall@1**: 最相似的样本是否是同类（最重要）
- **Recall@5**: 前5个最相似的样本中是否有同类
- **Recall@10**: 前10个最相似的样本中是否有同类

目标：
- Recall@1 > 80%
- Recall@5 > 95%

## 常见问题

### 1. 显存不足

训练脚本会根据 GPU 显存自动调整 batch_size，但如果仍然不足：

**方案1**: 手动减小 batch_size：
```bash
python -m training.train --batch_size 16
```

**方案2**: 使用梯度累积（需要修改代码）

**方案3**: 使用更小的模型：
```python
# 在 config.py 中
model_name: str = "vit_small_patch16_224"  # 更小的模型
```

**显存优化技巧**：
- 启用混合精度训练（已默认启用）
- 减少 `num_workers`（减少 CPU 内存占用）
- 关闭数据增强（测试时）

### 2. 训练太慢

**GPU 训练优化**（已自动启用）：
- ✅ 混合精度训练（FP16）
- ✅ cuDNN 自动调优
- ✅ TensorFloat-32 (TF32) 加速（Ampere+ GPU）
- ✅ 非阻塞数据传输（pin_memory）
- ✅ 数据预取（prefetch_factor）

**如果仍然慢**：
- 检查是否真的在使用 GPU（查看日志中的 GPU 信息）
- 增加 `batch_size`（如果显存充足）
- 增加 `num_workers`（如果 CPU 核心数多）
- 确保数据在 SSD 上（而非 HDD）

**CPU 训练**（不推荐）：
- CPU 训练速度约为 GPU 的 1/50 - 1/100
- 50 epochs 可能需要数天时间

### 3. 过拟合

- 增加数据增强强度
- 增加 dropout
- 减少训练轮数
- 使用更小的学习率

### 4. 匹配效果仍不理想

考虑以下改进：

1. **增加训练数据**：收集更多狗狗图片，特别是不同角度、光照的图片
2. **使用更强的模型**：如 `vit_large_patch16_224`
3. **使用 ArcFace Loss**：在 `train.py` 中启用组合损失
4. **调整 margin**：Triplet Loss 的 margin 参数

## 进阶优化

### 使用 ArcFace Loss

修改 `train.py`：

```python
# 使用组合损失
from training.model import CombinedLoss

self.criterion = CombinedLoss(
    embedding_dim=config.embedding_dim,
    num_classes=self.num_classes,
    triplet_margin=0.5,
    arcface_margin=0.5
)
```

### 使用更强的 Backbone

```python
# 在 config.py 中
model_name: str = "vit_large_patch16_224"  # 更大的模型
feature_dim: int = 1024
```

### 硬负样本挖掘

在线硬负样本挖掘可以显著提升效果，需要修改 batch 采样策略。

## 参考资料

- [Stanford Dogs Dataset](http://vision.stanford.edu/aditya86/ImageNetDogs/)
- [Vision Transformer (ViT)](https://arxiv.org/abs/2010.11929)
- [FaceNet: Triplet Loss](https://arxiv.org/abs/1503.03832)
- [ArcFace Loss](https://arxiv.org/abs/1801.07698)
- [timm 模型库](https://github.com/huggingface/pytorch-image-models)
