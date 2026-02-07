# Backbone 冻结 vs 解冻：训练策略说明

## 一、是什么

- **Backbone（骨干网络）**：ConvNeXt-Base，负责从图像提取 1024 维特征，参数量大、已在 ImageNet 上预训练。
- **Embedding Head**：紧跟 backbone 的几层（Linear + BN + GELU + Dropout + Linear），把 1024 维映射到 512 维嵌入，参数量小。
- **冻结 Backbone**：`backbone.parameters()` 的 `requires_grad = False`，梯度不更新 backbone，**只训练 Embedding Head**。
- **解冻 Backbone**：`requires_grad = True`，**全模型参与训练**（backbone + head 都更新）。

---

## 二、目的与作用对比

| 维度 | Backbone 冻结 | Backbone 解冻 |
|-----|----------------|----------------|
| **目的** | 小数据集下先只学“适配层”，避免破坏预训练特征、减轻过拟合 | 在已有较好特征基础上，微调整个特征提取，提升与当前任务的匹配度 |
| **更新参数** | 仅 Embedding Head（少量参数） | Backbone + Head（全部参数） |
| **学习率** | Head 用配置的 `learning_rate`（如 2e-4） | Head 仍用 `learning_rate`，Backbone 用其 **1/10**（如 2e-5），防止大步更新破坏预训练 |
| **过拟合风险** | 低：可训练参数少，更依赖预训练特征 | 高：参数多，数据少时容易过拟合 |
| **表达能力** | 受限于预训练特征 + 新 head，适合数据很少时 | 可针对犬脸/细粒度任务微调特征，数据足够时潜力更大 |
| **训练稳定性** | 高：梯度只更新 head，训练更稳 | 需配合较小 backbone 学习率、早停等，否则易震荡或过拟合 |

---

## 三、本项目的两阶段策略

代码里采用 **“先冻结再解冻”** 的分阶段训练（`train.py` + `config.py`）：

1. **阶段一（例如 Epoch 1 ~ 4）**  
   - `freeze_backbone=True`，只训练 Embedding Head。  
   - 作用：用少量数据先学好“从预训练特征到犬只 ID”的映射，**避免一开始就动 backbone 导致过拟合或训练不稳**。

2. **阶段二（从 `unfreeze_epoch` 起，例如 Epoch 5 开始）**  
   - 在某个 epoch（默认 `unfreeze_epoch=5`）调用 `model.unfreeze_backbone()`，并**重建优化器**，把 backbone 参数加进去，backbone 使用 `learning_rate * 0.1`。  
   - 作用：在 head 已经学得不错的前提下，**微调 backbone**，让特征更贴合犬脸重识别任务，提升 Recall@1 等指标的上限。

相关配置（`config.py`）：

```python
freeze_backbone: bool = True   # 前 N 个 epoch 冻结 backbone
unfreeze_epoch: int = 5        # 第 N 个 epoch 解冻 backbone
```

---

## 四、何时用冻结 / 解冻

- **数据很少（如几百张、类别少）**：建议**只冻结**或**很晚解冻**（如 unfreeze_epoch=10），甚至 `freeze_backbone=True` 且不解冻，以减少过拟合。
- **数据量中等（几千张、几十类）**：当前默认“前 5 个 epoch 冻结、第 5 个 epoch 解冻”是合理起点；可根据验证 Recall@1 与过拟合情况，调大或调小 `unfreeze_epoch`。
- **数据很多**：可以**一开始就解冻**（`freeze_backbone=False`），或较早解冻，让 backbone 尽早参与微调。

---

## 五、小结

- **冻结**：少参数、防过拟合、训练稳，适合小数据；代价是特征完全依赖预训练，任务适配有限。  
- **解冻**：全模型微调、任务适配更强，潜力大；代价是更容易过拟合，需要较小 backbone 学习率和早停等控制。  
- **本项目**：通过“先冻结再在指定 epoch 解冻”的两阶段策略，在**小数据集上先稳后精**，兼顾稳定性与效果。
