# 过拟合说明与最佳模型使用

## 您的训练情况

从日志可见：
- **Epoch 1**: Recall@1 = **0.8051**（验证集最佳）
- Epoch 2–7: Recall@1 持续下降（0.75 → 0.51）
- 训练损失在 Epoch 2 最低，但验证 Recall@1 从 Epoch 1 起就变差

这是典型的**过拟合**：模型在训练集上越学越“死”，在验证集上反而变差。

## 代码已做的修改

1. **按验证 Recall@1 保存最佳模型**
   - 之前：按训练损失（train loss）保存，容易选到过拟合的 epoch
   - 现在：按验证 **Recall@1** 保存，选的是验证集上表现最好的模型

2. **早停（Early Stopping）**
   - 若验证 Recall@1 连续 **10 个 epoch** 没有提升，自动停止训练
   - 默认 `early_stop_patience=10`，可在 config 或后续命令行参数里改

3. **弃用警告修复**
   - `GradScaler()` → `GradScaler('cuda')`
   - `autocast()` → `autocast('cuda')`

## 当前训练该怎么用

您已经跑到的 **Epoch 1** 的 checkpoint 才是验证集上最好的：

- 文件：`D:\models\dog_vit_finetuned\checkpoint_epoch_1.pth`
- 对应：Recall@1 = 0.8051

**推荐做法**：

1. **用 Epoch 1 做推理/导出**
   ```python
   # 加载 Epoch 1 的权重用于推理
   checkpoint = torch.load(r'D:\models\dog_vit_finetuned\checkpoint_epoch_1.pth', map_location='cuda')
   model.load_state_dict(checkpoint['model_state_dict'])
   ```

2. **或先停掉当前训练**（Ctrl+C），用更新后的代码重新训练：
   - 会按 Recall@1 保存 best_model
   - 会早停，避免继续过拟合

3. **重新训练时**可考虑：
   - 减小学习率：`--learning_rate 5e-5`
   - 增加 weight_decay（在 config 里调大）
   - 或减少总 epoch，配合早停

## 导出当前最佳（Epoch 1）并在业务中使用

### 1. 导出推理用模型文件

在项目根目录执行：

```powershell
python training/export_checkpoint_for_inference.py --checkpoint D:\models\dog_vit_finetuned\checkpoint_epoch_1.pth --output D:\models\dog_vit_finetuned\dog_feature_extractor.pth
```

会生成 `dog_feature_extractor.pth`，供 AI 服务加载。

### 2. 在业务中使用

完整步骤见：**ai-service/业务使用微调模型.md**

## 小结

- 验证集上**最佳模型是 Epoch 1**（Recall@1 = 0.8051）。
- 训练脚本已改为按 **Recall@1** 保存 best、并支持早停。
- 当前已训练的 best_model.pth 是按旧逻辑（train loss）选的，若要按验证效果选，请用 `checkpoint_epoch_1.pth` 或按上面步骤导出。
