第一次训练：
基础模型：vit_base_patch16_224
数据集：Stanford Dogs Dataset
训练配置：
batch_size: int = 32
num_epochs: int = 50
learning_rate: float = 1e-4
weight_decay: float = 1e-4
warmup_epochs: int = 5
gradient_accumulation_steps: int = 1
# 度量学习配置
margin: float = 0.5  # Triplet Loss margin
mining_type: str = "hard"  # hard, semi-hard, all

训练日志
2026-02-05 19:25:21,869 - __main__ - INFO - ============================================================
2026-02-05 19:25:21,869 - __main__ - INFO - GPU 信息:
2026-02-05 19:25:21,869 - __main__ - INFO -   设备数量: 1
2026-02-05 19:25:21,869 - __main__ - INFO -   当前设备: NVIDIA GeForce GTX 1660 Ti
2026-02-05 19:25:21,869 - __main__ - INFO -   总显存: 6.00 GB
2026-02-05 19:25:21,869 - __main__ - INFO -   ⚠  检测到较小专用显存或共享显存配置
2026-02-05 19:25:21,869 - __main__ - INFO -   建议使用较小的 batch_size 和梯度累积
2026-02-05 19:25:21,869 - __main__ - INFO -   当前使用: 0.00 GB / 0.00 GB
2026-02-05 19:25:21,869 - __main__ - INFO -   CUDA 版本: 11.8
2026-02-05 19:25:21,869 - __main__ - INFO -   cuDNN 版本: 90100
2026-02-05 19:25:21,869 - __main__ - INFO -   TF32 已启用: True
2026-02-05 19:25:21,869 - __main__ - INFO - ============================================================
2026-02-05 19:25:23,171 - __main__ - INFO - 检测到共享显存配置或小显存 GPU (6.0 GB)
2026-02-05 19:25:23,171 - __main__ - INFO -   自动启用梯度累积: 4 步
2026-02-05 19:25:23,171 - __main__ - INFO -   有效 batch_size: 32
2026-02-05 19:25:23,171 - __main__ - INFO - 根据 GPU 显存 (6.0 GB) 自动调整 batch_size: 32 -> 8
2026-02-05 19:25:23,172 - __main__ - INFO - Creating data loaders...
2026-02-05 19:25:23,537 - dataset - INFO - Loaded 12000 samples from train split
2026-02-05 19:25:23,537 - dataset - INFO - Number of classes: 120
2026-02-05 19:25:23,749 - dataset - INFO - Loaded 8580 samples from test split
2026-02-05 19:25:23,749 - dataset - INFO - Number of classes: 120
2026-02-05 19:25:23,750 - __main__ - INFO - Number of classes: 120
2026-02-05 19:25:23,750 - __main__ - INFO - Creating model...
2026-02-05 19:25:25,350 - timm.models._builder - INFO - Loading pretrained weights from Hugging Face hub (timm/vit_base_patch16_224.augreg2_in21k_ft_in1k)
2026-02-05 19:25:30,555 - httpx - INFO - HTTP Request: HEAD https://huggingface.co/timm/vit_base_patch16_224.augreg2_in21k_ft_in1k/resolve/main/model.safetensors "HTTP/1.1 302 Found"
2026-02-05 19:25:30,558 - timm.models._hub - INFO - [timm/vit_base_patch16_224.augreg2_in21k_ft_in1k] Safe alternative available for 'pytorch_model.bin' (as 'model.safetensors'). Loading weights using safetensors.
2026-02-05 19:25:30,784 - model - INFO - Backbone output dimension: 768
2026-02-05 19:25:30,798 - model - INFO - Model initialized: vit_base_patch16_224, embedding_dim=512
2026-02-05 19:25:31,058 - __main__ - INFO - 梯度累积步数: 4
D:\cy_work1\Identification\training\train.py:107: FutureWarning: `torch.cuda.amp.GradScaler(args...)` is deprecated. Please use `torch.amp.GradScaler('cuda', args...)` instead.
  self.scaler = GradScaler()
2026-02-05 19:25:31,058 - __main__ - INFO - Starting training...
2026-02-05 19:25:31,059 - __main__ - INFO - Config: TrainingConfig(dataset_name='stanford_dogs', data_root='D:\\datasets\\stanford_dogs', model_name='vit_base_patch16_224', pretrained=True, feature_dim=768, embedding_dim=512, batch_size=8, num_epochs=50, learning_rate=0.0001, weight_decay=0.0001, warmup_epochs=5, gradient_accumulation_steps=4, margin=0.5, mining_type='hard', image_size=224, use_augmentation=True, output_dir='D:\\models\\dog_vit_finetuned', save_every_epochs=5, device='cuda', num_workers=4, log_every_steps=50, eval_every_epochs=1)
2026-02-05 19:25:31,059 - __main__ - INFO - 已清理 GPU 缓存
Epoch 1 (eff_batch=32):   0%|          | 0/1500 [00:00<?, ?it/s]D:\cy_work1\Identification\training\train.py:267: FutureWarning: `torch.cuda.amp.autocast(args...)` is deprecated. Please use `torch.amp.autocast('cuda', args...)` instead.
  with autocast():
Epoch 1 (eff_batch=32): 100%|██████████| 1500/1500 [1:50:40<00:00,  4.43s/it, loss=0.2410, lr=0.000010, acc=4/4]
2026-02-05 21:16:11,941 - __main__ - INFO - Epoch 1, Train Loss: 0.2410
Evaluating: 100%|██████████| 1073/1073 [02:13<00:00,  8.06it/s]
2026-02-05 21:18:27,177 - __main__ - INFO - Recall@1: 0.8051, Recall@5: 0.9319, Recall@10: 0.9554
2026-02-05 21:18:28,950 - __main__ - INFO - Saved checkpoint: D:\models\dog_vit_finetuned\checkpoint_epoch_1.pth
2026-02-05 21:18:30,805 - __main__ - INFO - Saved best model: D:\models\dog_vit_finetuned\best_model.pth
Epoch 2 (eff_batch=32): 100%|██████████| 1500/1500 [1:50:18<00:00,  4.41s/it, loss=0.1444, lr=0.000028, acc=4/4]
2026-02-05 23:08:49,538 - __main__ - INFO - Epoch 2, Train Loss: 0.1444
Evaluating: 100%|██████████| 1073/1073 [01:56<00:00,  9.25it/s]
2026-02-05 23:10:47,216 - __main__ - INFO - Recall@1: 0.7515, Recall@5: 0.9092, Recall@10: 0.9420
2026-02-05 23:10:48,314 - __main__ - INFO - Saved checkpoint: D:\models\dog_vit_finetuned\checkpoint_epoch_2.pth
2026-02-05 23:10:49,594 - __main__ - INFO - Saved best model: D:\models\dog_vit_finetuned\best_model.pth
Epoch 3 (eff_batch=32): 100%|██████████| 1500/1500 [1:50:59<00:00,  4.44s/it, loss=0.1648, lr=0.000046, acc=4/4]
2026-02-06 01:01:48,819 - __main__ - INFO - Epoch 3, Train Loss: 0.1648
Evaluating: 100%|██████████| 1073/1073 [01:55<00:00,  9.26it/s]
2026-02-06 01:03:46,492 - __main__ - INFO - Recall@1: 0.7055, Recall@5: 0.8846, Recall@10: 0.9218
Epoch 4 (eff_batch=32): 100%|██████████| 1500/1500 [1:50:19<00:00,  4.41s/it, loss=0.1902, lr=0.000064, acc=4/4]
2026-02-06 02:54:05,924 - __main__ - INFO - Epoch 4, Train Loss: 0.1902
Evaluating: 100%|██████████| 1073/1073 [01:56<00:00,  9.22it/s]
2026-02-06 02:56:03,838 - __main__ - INFO - Recall@1: 0.6177, Recall@5: 0.8308, Recall@10: 0.8816
Epoch 5 (eff_batch=32): 100%|██████████| 1500/1500 [1:50:19<00:00,  4.41s/it, loss=0.2238, lr=0.000082, acc=4/4]
2026-02-06 04:46:23,263 - __main__ - INFO - Epoch 5, Train Loss: 0.2238
D:\cy_work1\Identification\training\.venv\Lib\site-packages\torch\optim\lr_scheduler.py:198: UserWarning: The epoch parameter in `scheduler.step()` was not necessary and is being deprecated where possible. Please use `scheduler.step()` to step the scheduler. During the deprecation, if epoch is different from None, the closed form is used instead of the new chainable form, where available. Please open an issue if you are unable to replicate your use case: https://github.com/pytorch/pytorch/issues/new/choose.
  warnings.warn(EPOCH_DEPRECATION_WARNING, UserWarning)
Evaluating: 100%|██████████| 1073/1073 [01:55<00:00,  9.26it/s]
2026-02-06 04:48:21,007 - __main__ - INFO - Recall@1: 0.5758, Recall@5: 0.8026, Recall@10: 0.8628
2026-02-06 04:48:22,215 - __main__ - INFO - Saved checkpoint: D:\models\dog_vit_finetuned\checkpoint_epoch_5.pth
Epoch 6 (eff_batch=32): 100%|██████████| 1500/1500 [1:50:17<00:00,  4.41s/it, loss=0.2764, lr=0.000100, acc=4/4]
2026-02-06 06:38:39,817 - __main__ - INFO - Epoch 6, Train Loss: 0.2764
Evaluating: 100%|██████████| 1073/1073 [01:55<00:00,  9.25it/s]
2026-02-06 06:40:37,398 - __main__ - INFO - Recall@1: 0.5389, Recall@5: 0.7918, Recall@10: 0.8527
Epoch 7 (eff_batch=32): 100%|██████████| 1500/1500 [1:50:18<00:00,  4.41s/it, loss=0.2536, lr=0.000100, acc=4/4]
2026-02-06 08:30:56,331 - __main__ - INFO - Epoch 7, Train Loss: 0.2536
Evaluating: 100%|██████████| 1073/1073 [01:55<00:00,  9.26it/s]
2026-02-06 08:32:54,119 - __main__ - INFO - Recall@1: 0.5111, Recall@5: 0.7670, Recall@10: 0.8350
Epoch 8 (eff_batch=32):  69%|██████▊   | 1030/1500 [1:15:55<35:34,  4.54s/it, loss=0.2690, lr=0.000100, acc=2/4]

效果最好的模型是第1轮，准确率0.8051
导出模型测试对比结果：
相同条件下匹配率从77%提升到




第二次训练
基础模型：vit_base_patch16_224
数据集：Stanford Dogs Dataset
训练配置：
batch_size: int = 32
num_epochs: int = 50
learning_rate: float = 2e-5        # 第三轮：降低学习率，减缓过拟合
weight_decay: float = 5e-4         # 加大正则化，抑制过拟合
warmup_epochs: int = 3             # 缩短 warmup，让模型尽早稳定学习
gradient_accumulation_steps: int = 1
label_smoothing: float = 0.1       # 标签平滑，减缓过拟合
# 度量学习配置
margin: float = 0.3               # 降低 margin，让模型更稳定地学习细粒度差异
mining_type: str = "semi-hard"     # 改为 semi-hard mining，比 hard 更稳定



