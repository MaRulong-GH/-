# 使用 DogFaceNet 数据集训练（个体识别）

## 为什么使用 DogFaceNet？

| 数据集 | Stanford Dogs | DogFaceNet |
|--------|---------------|------------|
| 标注方式 | 按**品种**分类（120 个品种） | 按**个体**标注（1,393 只不同的狗） |
| 图片数 | ~20,580 张 | 8,363 张 |
| 训练目标 | 学会区分不同品种 | 学会区分**同品种**不同个体 |
| 适合场景 | 品种识别 | **个体识别**（你的业务场景） |

你的业务是"上传一张照片，精确匹配到已注册的那只狗"，DogFaceNet 更贴合这个需求。

---

## 详细步骤

### 第一步：下载 DogFaceNet 数据集

1. 打开 GitHub Release 页面:
   https://github.com/GuillaumeMougeot/DogFaceNet/releases

2. 下载 `The DogFaceNet Dataset 1` 中的压缩文件（约 500MB）

3. 解压到 `D:\datasets\dogfacenet\`

解压后的目录结构应该是：
```
D:\datasets\dogfacenet\
├── 0001\          ← 每个文件夹是一只狗
│   ├── 001.jpg
│   ├── 002.jpg
│   └── ...
├── 0002\
│   ├── 001.jpg
│   └── ...
├── ...
├── classes_train.txt  ← 训练集类别列表（可选）
└── classes_test.txt   ← 测试集类别列表（可选）
```

**注意**：如果解压后多了一层目录（如 `D:\datasets\dogfacenet\dogfacenet\0001\`），
需要把内层的文件夹移到 `D:\datasets\dogfacenet\` 下，确保 `D:\datasets\dogfacenet\0001\` 直接包含图片。

### 第二步：确认当前配置

打开 `training/config.py`，确认以下配置：

```python
# 数据集配置
dataset_name: str = "dogfacenet"                     # 使用 DogFaceNet 数据集
data_root: str = r"D:\datasets\dogfacenet"           # DogFaceNet 数据集路径

# 从之前最佳 checkpoint 继续训练
resume_from: Optional[str] = r"D:/models/dog_vit_finetuned2/checkpoint_epoch_1.pth"

# 保存到新目录
output_dir: str = r"D:\models\dog_vit_dogfacenet"
```

当前配置已默认设置好，确认路径正确即可。

### 第三步：运行训练

直接在 IDE 中运行 `training/train.py`，或在终端执行：

```powershell
cd D:\cy_work1\Identification
python training/train.py
```

训练开始后应看到日志：
```
[DogFaceNet] Loaded XXXX samples from train split
[DogFaceNet] Number of individuals: ~1114
📦 训练模型来源: D:/models/dog_vit_finetuned2/checkpoint_epoch_1.pth
💾 模型输出目录: D:\models\dog_vit_dogfacenet
```

### 第四步：训练结束后导出模型

找到 `D:\models\dog_vit_dogfacenet\` 中的 `best_model.pth`（验证 Recall@1 最高的模型），导出：

```powershell
python training/export_checkpoint_for_inference.py --checkpoint D:/models/dog_vit_dogfacenet/best_model.pth --output D:/models/dog_vit_dogfacenet/dog_feature_extractor.pth
```

### 第五步：在业务中使用

修改 `ai-service/.env`：

```ini
USE_FINETUNED_MODEL=true
FEATURE_DIM=512
FINETUNED_MODEL_PATH=D:/models/dog_vit_dogfacenet/dog_feature_extractor.pth
```

重启 AI 服务。

---

## 可选：合并两个数据集训练

如果想同时用 Stanford Dogs（品种特征）+ DogFaceNet（个体特征），修改 config.py：

```python
dataset_name: str = "combined"
data_root: str = r"D:\datasets\dogfacenet"           # DogFaceNet 路径
stanford_dogs_root: str = r"D:\datasets\stanford_dogs"  # Stanford Dogs 路径
```

合并训练让模型同时学习品种特征和个体差异特征。

---

## 当前训练参数说明

| 参数 | 值 | 说明 |
|------|-----|------|
| dataset_name | dogfacenet | 使用 DogFaceNet 个体识别数据集 |
| learning_rate | 2e-5 | 较低学习率，在已有微调基础上精调 |
| weight_decay | 5e-4 | 较大正则化，防止过拟合 |
| margin | 0.3 | Triplet Loss margin，适合细粒度差异 |
| mining_type | semi-hard | 比 hard mining 更稳定 |
| use_strong_augmentation | True | 强数据增强，模拟真实拍摄场景 |
| resume_from | dog_vit_finetuned2/checkpoint_epoch_1.pth | 基于已有微调模型继续训练 |
| output_dir | dog_vit_dogfacenet | 保存到新目录 |

---

## 常见问题

### Q: 下载慢怎么办？
GitHub Release 可能较慢，可以：
- 使用科学上网
- 使用 Gitee 镜像: https://gitee.com/cy_0728/DogFaceNet

### Q: 解压后目录结构不对？
确保 `D:\datasets\dogfacenet\` 下直接是数字命名的文件夹（如 `0001`、`0002`），
每个文件夹里直接是 .jpg 图片文件。

### Q: 训练时报 "每个类别图片数不足"？
DogFaceNet 要求每个个体至少 2 张照片（用于生成 Triplet），
图片不足的个体会自动跳过。
