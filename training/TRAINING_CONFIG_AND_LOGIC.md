# 当前训练配置与逻辑说明

## 一、配置总览（config.py）

| 分类 | 配置项 | 默认值 | 说明 |
|------|--------|--------|------|
| **数据集** | dataset_name | dogfacenet | stanford_dogs / dogfacenet / combined |
| | data_root | D:\datasets\dogfacenet | 主数据集根目录 |
| | stanford_dogs_root | D:\datasets\stanford_dogs | combined 时 Stanford Dogs 路径 |
| **模型** | model_name | convnext_base.fb_in22k_ft_in1k | ConvNeXt-Base 预训练 |
| | pretrained | True | 使用 ImageNet-22k 预训练权重 |
| | embedding_dim | 512 | 最终嵌入维度（向量库） |
| | dropout | 0.3 | Embedding Head dropout |
| **损失** | loss_type | arcface | arcface / triplet / combined |
| | arcface_scale | 30.0 | ArcFace 缩放 s |
| | arcface_margin | 0.5 | ArcFace 角度间隔 m（弧度） |
| | label_smoothing | 0.1 | 标签平滑 |
| **训练** | batch_size | 32 | 会根据显存自动调整 |
| | num_epochs | 50 | 总轮次 |
| | learning_rate | 2e-4 | Head 学习率；Backbone 解冻后用 lr*0.1 |
| | weight_decay | 5e-2 | AdamW 权重衰减 |
| | warmup_epochs | 5 | 线性 warmup 轮次 |
| | gradient_accumulation_steps | 1 | 梯度累积步数（小显存时会自动增大） |
| **Backbone 冻结** | freeze_backbone | True | 前 N 轮只训 Head |
| | unfreeze_epoch | 5 | 第 N 轮解冻 Backbone |
| **数据增强** | image_size | 224 | 输入尺寸 |
| | use_augmentation | True | 是否增强 |
| | use_strong_augmentation | True | 强增强（个体识别推荐） |
| **保存** | output_dir | D:\models\dog_convnext_arcface | 模型输出目录 |
| | save_every_epochs | 5 | 每 N 轮保存一次 |
| | resume_from | None | 从 checkpoint 恢复路径 |
| **设备/日志** | device | cuda | cuda / cpu |
| | num_workers | 4 | DataLoader 进程数 |
| | log_every_steps | 50 | 每 N 步打印 loss |
| | eval_every_epochs | 1 | 每 N 轮评估一次 |
| **早停** | early_stop_patience | 10 | Recall@1 连续 N 轮不提升则停止 |

**说明**：`use_detection`、`yolo_model`、`yolo_confidence`、`detection_padding` 在 config 中定义，**当前训练流程未使用**（检测裁剪建议离线预处理）。

---

## 二、训练逻辑流程（train.py）

### 1. 初始化（Trainer.__init__）

1. **设备**：优先 CUDA，无 GPU 则 CPU；打印 GPU 信息。
2. **Batch 与梯度累积**：根据显存自动调整 batch_size（&lt;8GB 减半并可能启用梯度累积）。
3. **数据加载**：
   - 调用 `create_dataloaders(config.data_root, batch_size, image_size, ...)`；
   - `dataset_name` → 选 StanfordDogs / DogFaceNet / combined；
   - `loss_type` → ArcFace 用普通 (image, label)，Triplet/Combined 用 `TripletDataset` 包装；
   - `use_strong_augmentation` 传给 `get_transforms`。
4. **模型**：`DogReIDModel(ConvNeXt-Base + Embedding Head)`，可选 `freeze_backbone=True`。
5. **损失**：按 `loss_type` 创建 ArcFace / Triplet / Combined。
6. **优化器**：分层学习率——Head 用 `learning_rate`，Backbone 未冻结时用 `lr*0.1`；ArcFace 的 W 也进优化器。
7. **学习率调度**：前 warmup_epochs 线性 warmup，之后 CosineAnnealing 到 1e-6。
8. **混合精度**：`GradScaler` + `autocast`（GPU 时）。
9. **恢复**：若 `resume_from` 有路径则 `_load_checkpoint`，恢复 epoch、best_recall_at_1、optimizer/scheduler 不在此处恢复（仅模型 + 部分状态）。

### 2. 每个 Epoch 内逻辑（train 主循环）

```
for epoch in range(start_epoch, num_epochs + 1):
    1. 解冻策略：若 freeze_backbone 且 epoch >= unfreeze_epoch
       → model.unfreeze_backbone()，重建 optimizer（加入 backbone 参数）
    2. 训练一轮：train_epoch_arcface / train_epoch_triplet / train_epoch_combined
       - 前向：image → model → embedding，再算 loss（ArcFace/Triplet/Combined）
       - 梯度累积、混合精度、梯度裁剪 max_norm=1.0
    3. scheduler.step()
    4. 若 epoch % eval_every_epochs == 0：
       - evaluate()：测试集提取特征，算 Recall@1/5/10
       - 若 Recall@1 > best_recall_at_1 → 更新 best，patience_counter=0，可 save_checkpoint
       - 否则 patience_counter += 1；若 >= early_stop_patience → break（早停）
       - 若 epoch % save_every_epochs == 0 或 is_best → save_checkpoint
    5. 循环结束
    6. export_model()：用 best_model.pth 导出 dog_feature_extractor.pth
```

### 3. 三种损失对应的数据与训练

| loss_type | 数据形式 | 训练函数 | 说明 |
|-----------|----------|----------|------|
| arcface | (image, label) | train_epoch_arcface | 标准分类式，embedding + ArcFace CE |
| triplet | (anchor, pos, neg, label) | train_epoch_triplet | TripletDataset 采样，TripletLoss |
| combined | (anchor, pos, neg, label) | train_epoch_combined | 同上采样，CombinedLoss(Triplet+ArcFace) |

### 4. 评估与保存

- **评估**：测试集所有样本提特征，余弦相似度矩阵，算 Recall@1/5/10（同一 label 是否出现在 top-k）。
- **最佳模型**：按 **验证 Recall@1** 选最佳，保存为 `best_model.pth`；每 save_every_epochs 再存 `checkpoint_epoch_N.pth`。
- **早停**：Recall@1 连续 `early_stop_patience` 个 epoch 未提升则停止训练。
- **导出**：训练结束后用 best 权重导出 `dog_feature_extractor.pth`（仅模型权重+config），供推理/向量服务使用。

---

## 三、数据流（dataset.py）

- **create_dataloaders**：根据 `dataset_name` 创建：
  - **dogfacenet**：DogFaceNetDataset（按个体文件夹），train/test 划分（或 classes_train/test.txt）；
  - **stanford_dogs**：StanfordDogsDataset（按品种）；
  - **combined**：合并两者，DogFaceNet 标签加 offset，用 _CombinedDataset 统一接口。
- **use_triplet=True**：用 TripletDataset 包装 train_base，每个 __getitem__ 返回 (anchor, positive, negative, label)。
- **get_transforms**：训练时 Resize→RandomCrop→翻转/旋转/ColorJitter 等；`use_strong_augmentation=True` 时增加 RandomPerspective、GaussianBlur、RandomGrayscale、RandomErasing；测试时仅 Resize + Normalize。

---

## 四、命令行入口（train.py main）

- 只覆盖部分配置：`--output_dir, --batch_size, --num_epochs, --learning_rate, --device, --resume`。
- 其余一律用 `config.py` 的默认值（如 dataset_name、loss_type、freeze_backbone、unfreeze_epoch 等）。

---

## 五、小结

- **配置**：以 config.py 为准；数据集/模型/损失/训练/早停/保存等都在其中，YOLOv8 检测相关项未接入训练。
- **逻辑**：设备与 batch 自适应 → 建 DataLoader（按 dataset_name 与 loss_type）→ 建模型与损失 → 分层优化器与 LR 调度 → 按 epoch 执行解冻→训练→评估→按 Recall@1 保存与早停 → 最后导出 best 为推理用 pth。
