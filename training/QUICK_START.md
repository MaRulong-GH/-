# 快速开始训练（6GB 显存配置）

## 🚀 一键启动（推荐）

### Windows
```bash
# 直接运行优化脚本
training\train_optimized.bat
```

### Linux/Mac
```bash
# 添加执行权限
chmod +x training/train_optimized.sh

# 运行
./training/train_optimized.sh
```

## 📊 诊断当前配置

在开始训练前，先诊断配置：

```bash
python training/diagnose_training.py
```

这会显示：
- GPU 信息
- 当前配置
- 推荐配置
- 优化建议

## ⚙️ 手动启动（自定义参数）

### 基础优化配置

```bash
python -m training.train \
    --data_root D:\datasets\stanford_dogs \
    --batch_size 8 \
    --gradient_accumulation_steps 4 \
    --num_workers 2
```

### 如果显存不足（OOM）

```bash
# 进一步减小 batch_size
python -m training.train \
    --batch_size 4 \
    --gradient_accumulation_steps 8 \
    --num_workers 2
```

### 如果训练速度慢

```bash
# 减少 num_workers（如果 CPU 核心少）
python -m training.train \
    --batch_size 8 \
    --gradient_accumulation_steps 4 \
    --num_workers 1
```

## 📈 监控训练

### 1. 查看训练进度

训练时会显示：
```
Epoch 1 (eff_batch=32): 10%|██      | 38/375 [02:15<20:30, loss=0.5234, lr=0.000100, acc=2/4]
```

**说明**：
- `eff_batch=32`: 有效 batch_size
- `acc=2/4`: 梯度累积进度（2/4 步）
- `loss`: 当前损失
- `lr`: 学习率

### 2. 监控 GPU（另一个终端）

```bash
# Windows
nvidia-smi -l 1

# Linux
watch -n 1 nvidia-smi
```

**检查要点**：
- GPU 利用率应该 > 80%
- 显存使用应该在 4-5 GB
- 如果利用率 < 50%，数据加载是瓶颈

### 3. 检查训练日志

训练开始时会显示：
```
============================================================
GPU 信息:
  总显存: 21.9 GB
  ⚠️  检测到较小专用显存或共享显存配置
  建议使用较小的 batch_size 和梯度累积
============================================================
检测到共享显存配置或小显存 GPU (21.9 GB)
  自动启用梯度累积: 4 步
  有效 batch_size: 32
根据 GPU 显存 (21.9 GB) 自动调整 batch_size: 32 -> 8
梯度累积步数: 4
```

## ⚠️ 常见问题

### Q1: 训练时出现 OOM（显存不足）

**解决方案**：
```bash
# 减小 batch_size
python -m training.train --batch_size 4 --gradient_accumulation_steps 8
```

### Q2: 训练速度很慢（>30秒/迭代）

**检查清单**：
1. ✅ 是否启用了梯度累积？查看日志中的 `梯度累积步数`
2. ✅ GPU 利用率是否 > 80%？运行 `nvidia-smi -l 1`
3. ✅ 数据集是否在 SSD 上？
4. ✅ num_workers 是否合适？尝试 1-2

**优化**：
```bash
# 减少 num_workers
python -m training.train --num_workers 1
```

### Q3: 如何知道训练是否正常？

**正常指标**：
- Loss 逐渐下降
- GPU 利用率 > 80%
- 显存使用稳定（不持续增长）
- 每个 epoch 时间相对稳定

**异常指标**：
- Loss 不下降或上升
- GPU 利用率 < 50%
- 频繁出现 OOM
- 训练速度突然变慢

## 📝 训练参数说明

| 参数 | 默认值 | 推荐值（6GB） | 说明 |
|------|--------|--------------|------|
| `batch_size` | 32 | 8 | 每个 batch 的样本数 |
| `gradient_accumulation_steps` | 1 | 4 | 梯度累积步数 |
| `num_workers` | 4 | 2 | 数据加载进程数 |
| `num_epochs` | 50 | 50 | 训练轮数 |
| `learning_rate` | 1e-4 | 1e-4 | 学习率 |

**有效 batch_size** = `batch_size` × `gradient_accumulation_steps`

## 🎯 预期训练时间

### 当前配置（优化后）
- **1 epoch**: ~1-2 小时
- **50 epochs**: ~50-100 小时（2-4 天）

### 如果速度仍然慢
考虑：
1. 使用更小的模型：`vit_small_patch16_224`
2. 减少训练数据（测试）
3. 云端训练（Google Colab Pro）

## 📞 需要帮助？

1. 运行诊断：`python training/diagnose_training.py`
2. 查看详细文档：`training/README.md`
3. 查看 GPU 配置指南：`training/GPU_CONFIG_6GB.md`
