# 6GB 专用显存 + 共享系统内存配置优化指南

## 配置说明

您的 GPU 配置：
- **专用显存**: 6 GB
- **共享系统内存**: 15.9 GB
- **总可用显存**: ~22 GB

这种配置通常出现在：
- 集成显卡（Intel Iris Xe）
- 某些移动 GPU
- 共享显存的笔记本 GPU

## 自动优化功能

训练脚本已针对您的配置进行了自动优化：

### 1. 自动 batch_size 调整
- 检测到小显存配置后，自动将 batch_size 从 32 调整为 **8**
- 如果仍然 OOM，可以手动进一步减小

### 2. 自动梯度累积
- 检测到小显存配置后，自动启用梯度累积（4 步）
- **有效 batch_size** = 8 × 4 = **32**（保持训练效果）

### 3. 混合精度训练
- 自动启用 FP16 混合精度，减少显存占用约 50%

## 推荐训练配置

### 基础配置（自动应用）

```bash
python -m training.train \
    --data_root D:\datasets\stanford_dogs \
    --batch_size 8 \
    --gradient_accumulation_steps 4
```

**说明**：
- `batch_size=8`: 适合 6GB 专用显存
- `gradient_accumulation_steps=4`: 模拟 batch_size=32 的效果
- 有效 batch_size = 8 × 4 = 32

### 如果仍然 OOM（显存不足）

**方案1**: 进一步减小 batch_size
```bash
python -m training.train --batch_size 4 --gradient_accumulation_steps 8
# 有效 batch_size = 4 × 8 = 32
```

**方案2**: 使用更小的模型
```python
# 在 config.py 中修改
model_name: str = "vit_small_patch16_224"  # 更小的模型
```

**方案3**: 减少 num_workers
```bash
python -m training.train --batch_size 8 --num_workers 2
```

## 性能预期

### 训练速度
- **GPU 训练**: 约 2-4 小时/50 epochs（取决于 GPU 型号）
- **共享显存**: 速度可能比纯专用显存慢 10-20%

### 显存使用
- **预期峰值**: 4-5 GB（专用显存）
- **共享显存**: 可能使用 2-4 GB（速度较慢）

## 监控训练

训练过程中会显示：
```
Epoch 1 (eff_batch=32)
loss: 0.5234, lr: 0.000100, acc: 2/4
GPU Memory: 4.23/5.12 GB
```

**说明**：
- `eff_batch=32`: 有效 batch_size
- `acc: 2/4`: 梯度累积进度（2/4 步）
- `GPU Memory`: 当前显存使用情况

## 常见问题

### Q1: 训练时出现 OOM（Out of Memory）错误

**解决方案**：
1. 减小 batch_size: `--batch_size 4`
2. 增加梯度累积: `--gradient_accumulation_steps 8`
3. 关闭数据增强（测试时）
4. 使用更小的模型

### Q2: 训练速度很慢

**可能原因**：
- 共享显存速度较慢（正常现象）
- CPU 内存不足导致频繁交换

**优化建议**：
- 确保有足够的系统内存（16GB+）
- 减少 num_workers（避免 CPU 内存竞争）
- 使用 SSD 存储数据集

### Q3: 如何知道是否在使用 GPU？

查看训练开始时的日志：
```
============================================================
GPU 信息:
  设备数量: 1
  当前设备: NVIDIA GeForce ...
  总显存: 21.9 GB
  ⚠️  检测到较小专用显存或共享显存配置
  建议使用较小的 batch_size 和梯度累积
============================================================
```

### Q4: 梯度累积会影响训练效果吗？

**不会**。梯度累积只是将多个小 batch 的梯度累积后再更新，效果等同于使用大 batch_size。

## 最佳实践

1. **首次训练**: 使用默认配置，让脚本自动调整
2. **如果 OOM**: 逐步减小 batch_size（8 → 4 → 2）
3. **监控显存**: 关注训练日志中的 GPU Memory 使用情况
4. **保存检查点**: 定期保存，避免训练中断导致丢失进度

## 示例训练命令

```bash
# 标准配置（推荐）
python -m training.train \
    --data_root D:\datasets\stanford_dogs \
    --output_dir D:\models\dog_vit_finetuned \
    --batch_size 8 \
    --gradient_accumulation_steps 4 \
    --num_epochs 50

# 如果 OOM，使用更小配置
python -m training.train \
    --batch_size 4 \
    --gradient_accumulation_steps 8 \
    --num_epochs 50

# 如果仍然 OOM，最小配置
python -m training.train \
    --batch_size 2 \
    --gradient_accumulation_steps 16 \
    --num_epochs 50
```

## 检查 GPU 环境

运行检查脚本：
```bash
python training/check_gpu.py
```

这会显示：
- GPU 信息
- 显存配置
- 推荐训练参数
