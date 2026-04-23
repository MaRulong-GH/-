"""
宠物狗重识别训练脚本

架构: YOLOv8 检测 + ConvNeXt-Base + ArcFace Loss
支持: ArcFace / Triplet / Combined 三种损失函数
策略: Backbone 冻结 → 解冻分阶段训练

配置说明:
    - 从 dog_config_example.py / cat_config_example.py 复制为 dog_config.py 或 cat_config.py
    - training/config.py 仅负责导入 TrainingConfig（见该文件说明）
"""
import os
import sys
import argparse
import logging
from tqdm import tqdm
import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import CosineAnnealingLR, LinearLR, SequentialLR
from torch.amp import GradScaler, autocast

# 添加项目路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import TrainingConfig
from dataset import create_dataloaders, get_transforms
from model import DogReIDModel, DogFeatureExtractor, ArcFaceLoss, TripletLoss, CombinedLoss

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Trainer:
    """训练器 - 支持 ArcFace / Triplet / Combined 损失"""

    def __init__(self, config: TrainingConfig):
        self.config = config
        self.loss_type = getattr(config, 'loss_type', 'arcface')

        # GPU 检测和配置
        self.device = self._setup_device(config.device)
        self._print_gpu_info()

        # 根据 GPU 显存自动调整 batch_size
        if self.device.type == 'cuda':
            self.config.batch_size = self._auto_adjust_batch_size(config.batch_size)
        self.gradient_accumulation_steps = self.config.gradient_accumulation_steps

        # 创建输出目录
        os.makedirs(config.output_dir, exist_ok=True)

        # 创建数据加载器
        # ArcFace 使用标准 (image, label) 对，不需要 Triplet 采样
        # Combined 模式需要 Triplet 采样
        use_triplet = self.loss_type in ("triplet", "combined")
        logger.info(f"Creating data loaders (loss_type={self.loss_type}, use_triplet={use_triplet})...")
        self.train_loader, self.test_loader = create_dataloaders(
            data_root=config.data_root,
            batch_size=self.config.batch_size,
            image_size=config.image_size,
            num_workers=config.num_workers,
            use_triplet=use_triplet,
            use_gpu=(self.device.type == 'cuda'),
            use_strong_augmentation=getattr(config, 'use_strong_augmentation', False),
            dataset_name=getattr(config, 'dataset_name', 'stanford_dogs'),
            stanford_dogs_root=getattr(config, 'stanford_dogs_root', None),
        )

        # 获取类别数量
        if use_triplet:
            train_dataset = self.train_loader.dataset.base_dataset
        else:
            train_dataset = self.train_loader.dataset
        self.num_classes = len(train_dataset.classes)
        logger.info(f"Number of classes/individuals: {self.num_classes}")

        # 创建模型
        logger.info("Creating model...")
        freeze = getattr(config, 'freeze_backbone', False)
        self.backbone_frozen = freeze  # 必须在 _create_optimizer 之前设置
        self.unfreeze_epoch = getattr(config, 'unfreeze_epoch', 5)
        self.model = DogReIDModel(
            model_name=config.model_name,
            pretrained=config.pretrained,
            embedding_dim=config.embedding_dim,
            dropout=getattr(config, 'dropout', 0.3),
            freeze_backbone=freeze,
        ).to(self.device)

        # 创建损失函数
        self.criterion = self._create_criterion()

        # 创建优化器（分层学习率：backbone 较低，head 较高）
        self.optimizer = self._create_optimizer()

        logger.info(f"梯度累积步数: {self.gradient_accumulation_steps}")

        # 学习率调度器
        warmup_scheduler = LinearLR(
            self.optimizer, start_factor=0.01, total_iters=config.warmup_epochs
        )
        main_scheduler = CosineAnnealingLR(
            self.optimizer, T_max=config.num_epochs - config.warmup_epochs, eta_min=1e-6
        )
        self.scheduler = SequentialLR(
            self.optimizer,
            schedulers=[warmup_scheduler, main_scheduler],
            milestones=[config.warmup_epochs],
        )

        # 混合精度训练
        self.scaler = GradScaler('cuda') if self.device.type == 'cuda' else GradScaler('cpu')

        # 最佳模型指标
        self.best_recall_at_1 = 0.0
        self.best_epoch = 0
        self.best_train_loss = float('inf')
        self.patience = getattr(config, 'early_stop_patience', 10)
        self.patience_counter = 0
        self.start_epoch = 1

        # 从 checkpoint 恢复
        self.resume_from_path = None
        if getattr(config, 'resume_from', None) and os.path.isfile(config.resume_from):
            self.resume_from_path = config.resume_from
            self._load_checkpoint(config.resume_from)

    def _create_criterion(self):
        """根据 loss_type 创建损失函数"""
        label_smoothing = getattr(self.config, 'label_smoothing', 0.0)

        if self.loss_type == "arcface":
            criterion = ArcFaceLoss(
                embedding_dim=self.config.embedding_dim,
                num_classes=self.num_classes,
                scale=getattr(self.config, 'arcface_scale', 30.0),
                margin=getattr(self.config, 'arcface_margin', 0.5),
                label_smoothing=label_smoothing,
            ).to(self.device)
            logger.info(f"损失函数: ArcFace (scale={self.config.arcface_scale}, margin={self.config.arcface_margin})")
        elif self.loss_type == "triplet":
            criterion = TripletLoss(margin=getattr(self.config, 'triplet_margin', 0.3))
            logger.info(f"损失函数: Triplet (margin={self.config.triplet_margin})")
        elif self.loss_type == "combined":
            criterion = CombinedLoss(
                embedding_dim=self.config.embedding_dim,
                num_classes=self.num_classes,
                triplet_margin=getattr(self.config, 'triplet_margin', 0.3),
                arcface_margin=getattr(self.config, 'arcface_margin', 0.5),
                arcface_scale=getattr(self.config, 'arcface_scale', 30.0),
                triplet_weight=getattr(self.config, 'triplet_weight', 0.3),
                arcface_weight=getattr(self.config, 'arcface_weight', 0.7),
                label_smoothing=label_smoothing,
            ).to(self.device)
            logger.info(f"损失函数: Combined (triplet_w={self.config.triplet_weight}, arcface_w={self.config.arcface_weight})")
        else:
            raise ValueError(f"未知 loss_type: {self.loss_type}")

        return criterion

    def _create_optimizer(self):
        """创建优化器（分层学习率）"""
        # 模型参数 + 损失函数参数（ArcFace 有可学习的权重）
        params = [
            {'params': self.model.embedding_head.parameters(), 'lr': self.config.learning_rate},
        ]
        # backbone 参数使用较低学习率（如果未冻结）
        if not self.backbone_frozen:
            params.append({
                'params': self.model.backbone.parameters(),
                'lr': self.config.learning_rate * 0.1,  # backbone 学习率为 head 的 1/10
            })
        # 损失函数参数
        if hasattr(self.criterion, 'parameters'):
            params.append({
                'params': self.criterion.parameters(),
                'lr': self.config.learning_rate,
            })

        return optim.AdamW(params, weight_decay=self.config.weight_decay)

    def _load_checkpoint(self, path: str):
        """从 checkpoint 恢复"""
        logger.info(f"从 checkpoint 恢复: {path}")
        checkpoint = torch.load(path, map_location=self.device)
        # 只恢复模型权重，允许部分不匹配（如从旧架构恢复）
        try:
            self.model.load_state_dict(checkpoint['model_state_dict'], strict=True)
        except RuntimeError as e:
            logger.warning(f"严格加载失败，尝试部分加载: {e}")
            state_dict = checkpoint['model_state_dict']
            model_dict = self.model.state_dict()
            # 过滤不匹配的键
            filtered = {k: v for k, v in state_dict.items()
                        if k in model_dict and v.shape == model_dict[k].shape}
            model_dict.update(filtered)
            self.model.load_state_dict(model_dict)
            logger.info(f"部分加载: {len(filtered)}/{len(state_dict)} 个参数")

        self.start_epoch = checkpoint.get('epoch', 0) + 1
        self.best_recall_at_1 = checkpoint.get('recall_at_1') or 0.0
        self.best_epoch = checkpoint.get('epoch', 0)
        self.best_train_loss = checkpoint.get('loss', float('inf'))
        logger.info(f"已恢复至 epoch {checkpoint.get('epoch', 0)}，将从 epoch {self.start_epoch} 继续")

    def _setup_device(self, preferred_device: str) -> torch.device:
        """设置训练设备"""
        if preferred_device.lower() == 'cuda' and torch.cuda.is_available():
            device = torch.device('cuda')
            torch.cuda.set_device(0)
            torch.backends.cudnn.benchmark = True
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.backends.cudnn.allow_tf32 = True
            logger.info("使用设备: GPU (CUDA)")
            return device
        elif torch.cuda.is_available():
            logger.warning(f"配置要求 {preferred_device}，但 CUDA 可用，自动切换到 GPU")
            return torch.device('cuda')
        else:
            logger.warning("=" * 60)
            logger.warning("未检测到 GPU，使用 CPU 训练（速度会很慢）")
            logger.warning("若本机有 NVIDIA 显卡，请安装 CUDA 版 PyTorch：")
            logger.warning("  https://pytorch.org/get-started/locally/ 选择 CUDA 版本后执行对应 pip 命令")
            logger.warning("  例如: pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121")
            logger.warning("=" * 60)
            return torch.device('cpu')

    def _print_gpu_info(self):
        """打印 GPU 信息"""
        if self.device.type == 'cuda':
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            logger.info("=" * 60)
            logger.info(f"GPU: {gpu_name}, 显存: {gpu_memory:.2f} GB")
            logger.info(f"CUDA: {torch.version.cuda}, cuDNN: {torch.backends.cudnn.version()}")
            logger.info("=" * 60)
        else:
            logger.info("=" * 60)
            logger.info("当前使用 CPU 训练（未检测到可用 GPU）")
            logger.info("=" * 60)

    def _auto_adjust_batch_size(self, initial_batch_size: int) -> int:
        """根据 GPU 显存自动调整 batch_size"""
        if self.device.type != 'cuda':
            return initial_batch_size
        try:
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            # ConvNeXt-Base 比 ViT-Base 更大，需要更保守的 batch_size
            if gpu_memory < 8:
                recommended = max(initial_batch_size // 4, 4)
                if self.config.gradient_accumulation_steps == 1:
                    self.config.gradient_accumulation_steps = 8
                    logger.info(f"小显存 ({gpu_memory:.1f} GB)，自动启用梯度累积: {self.config.gradient_accumulation_steps} 步")
            elif gpu_memory < 12:
                recommended = max(initial_batch_size // 2, 8)
                if self.config.gradient_accumulation_steps == 1:
                    self.config.gradient_accumulation_steps = 4
            elif gpu_memory >= 24:
                recommended = min(initial_batch_size * 2, 64)
            else:
                recommended = initial_batch_size

            if recommended != initial_batch_size:
                logger.info(f"显存 {gpu_memory:.1f} GB，batch_size: {initial_batch_size} → {recommended}")
            return recommended
        except Exception as e:
            logger.warning(f"无法自动调整 batch_size: {e}")
            return initial_batch_size

    # ==================== ArcFace 训练循环 ====================

    def train_epoch_arcface(self, epoch: int) -> float:
        """ArcFace 模式的训练 epoch（标准分类训练）"""
        self.model.train()
        total_loss = 0.0
        num_batches = 0
        accumulation_steps = self.gradient_accumulation_steps
        effective_batch_size = self.config.batch_size * accumulation_steps

        pbar = tqdm(self.train_loader, desc=f"Epoch {epoch} [ArcFace] (eff_bs={effective_batch_size})")
        self.optimizer.zero_grad()

        for batch_idx, (images, labels) in enumerate(pbar):
            images = images.to(self.device, non_blocking=True)
            labels = labels.to(self.device, non_blocking=True)

            with autocast('cuda' if self.device.type == 'cuda' else 'cpu'):
                embeddings = self.model(images, normalize=True)
                loss = self.criterion(embeddings, labels) / accumulation_steps

            self.scaler.scale(loss).backward()
            total_loss += loss.item() * accumulation_steps

            if (batch_idx + 1) % accumulation_steps == 0:
                self.scaler.unscale_(self.optimizer)
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                self.scaler.step(self.optimizer)
                self.scaler.update()
                self.optimizer.zero_grad()
                num_batches += 1

            current_loss = total_loss / max(num_batches, 1)
            pbar.set_postfix({
                'loss': f'{current_loss:.4f}',
                'lr': f'{self.optimizer.param_groups[0]["lr"]:.6f}',
            })

        # 处理最后一个不完整的累积批次
        if (batch_idx + 1) % accumulation_steps != 0:
            self.scaler.unscale_(self.optimizer)
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            self.scaler.step(self.optimizer)
            self.scaler.update()
            self.optimizer.zero_grad()
            num_batches += 1

        return total_loss / max(num_batches, 1)

    # ==================== Triplet 训练循环 ====================

    def train_epoch_triplet(self, epoch: int) -> float:
        """Triplet 模式的训练 epoch（三元组训练）"""
        self.model.train()
        total_loss = 0.0
        num_batches = 0
        accumulation_steps = self.gradient_accumulation_steps

        pbar = tqdm(self.train_loader, desc=f"Epoch {epoch} [Triplet]")
        self.optimizer.zero_grad()

        for batch_idx, (anchor, positive, negative, labels) in enumerate(pbar):
            anchor = anchor.to(self.device, non_blocking=True)
            positive = positive.to(self.device, non_blocking=True)
            negative = negative.to(self.device, non_blocking=True)

            with autocast('cuda' if self.device.type == 'cuda' else 'cpu'):
                anchor_emb = self.model(anchor)
                positive_emb = self.model(positive)
                negative_emb = self.model(negative)
                loss = self.criterion(anchor_emb, positive_emb, negative_emb) / accumulation_steps

            self.scaler.scale(loss).backward()
            total_loss += loss.item() * accumulation_steps

            if (batch_idx + 1) % accumulation_steps == 0:
                self.scaler.unscale_(self.optimizer)
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                self.scaler.step(self.optimizer)
                self.scaler.update()
                self.optimizer.zero_grad()
                num_batches += 1

            pbar.set_postfix({'loss': f'{total_loss / max(num_batches, 1):.4f}'})

        if (batch_idx + 1) % accumulation_steps != 0:
            self.scaler.unscale_(self.optimizer)
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            self.scaler.step(self.optimizer)
            self.scaler.update()
            self.optimizer.zero_grad()
            num_batches += 1

        return total_loss / max(num_batches, 1)

    # ==================== Combined 训练循环 ====================

    def train_epoch_combined(self, epoch: int) -> float:
        """Combined 模式（Triplet + ArcFace）"""
        self.model.train()
        total_loss = 0.0
        num_batches = 0
        accumulation_steps = self.gradient_accumulation_steps

        pbar = tqdm(self.train_loader, desc=f"Epoch {epoch} [Combined]")
        self.optimizer.zero_grad()

        for batch_idx, (anchor, positive, negative, labels) in enumerate(pbar):
            anchor = anchor.to(self.device, non_blocking=True)
            positive = positive.to(self.device, non_blocking=True)
            negative = negative.to(self.device, non_blocking=True)
            labels = labels.to(self.device, non_blocking=True)

            with autocast('cuda' if self.device.type == 'cuda' else 'cpu'):
                anchor_emb = self.model(anchor)
                positive_emb = self.model(positive)
                negative_emb = self.model(negative)
                loss = self.criterion(anchor_emb, positive_emb, negative_emb, labels) / accumulation_steps

            self.scaler.scale(loss).backward()
            total_loss += loss.item() * accumulation_steps

            if (batch_idx + 1) % accumulation_steps == 0:
                self.scaler.unscale_(self.optimizer)
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                self.scaler.step(self.optimizer)
                self.scaler.update()
                self.optimizer.zero_grad()
                num_batches += 1

            pbar.set_postfix({'loss': f'{total_loss / max(num_batches, 1):.4f}'})

        if (batch_idx + 1) % accumulation_steps != 0:
            self.scaler.unscale_(self.optimizer)
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            self.scaler.step(self.optimizer)
            self.scaler.update()
            self.optimizer.zero_grad()
            num_batches += 1

        return total_loss / max(num_batches, 1)

    # ==================== 评估 ====================

    @torch.no_grad()
    def evaluate(self) -> float:
        """评估模型（Recall@K）"""
        self.model.eval()
        all_features = []
        all_labels = []

        for images, labels in tqdm(self.test_loader, desc="Evaluating"):
            images = images.to(self.device, non_blocking=True)
            features = self.model.extract_features(images)
            all_features.append(features.cpu())
            all_labels.append(labels)

        all_features = torch.cat(all_features, dim=0)
        all_labels = torch.cat(all_labels, dim=0)

        recall_at_1 = self._compute_recall_at_k(all_features, all_labels, k=1)
        recall_at_5 = self._compute_recall_at_k(all_features, all_labels, k=5)
        recall_at_10 = self._compute_recall_at_k(all_features, all_labels, k=10)

        logger.info(f"Recall@1: {recall_at_1:.4f}, Recall@5: {recall_at_5:.4f}, Recall@10: {recall_at_10:.4f}")
        return recall_at_1

    def _compute_recall_at_k(self, features, labels, k=1):
        similarity = torch.mm(features, features.t())
        similarity.fill_diagonal_(-float('inf'))
        _, indices = similarity.topk(k, dim=1)
        correct = 0
        for i in range(len(labels)):
            if labels[i] in labels[indices[i]]:
                correct += 1
        return correct / len(labels)

    # ==================== 保存 ====================

    def save_checkpoint(self, epoch: int, loss: float, is_best: bool = False):
        checkpoint = {
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict(),
            'loss': loss,
            'recall_at_1': self.best_recall_at_1,
            'config': {
                'model_name': self.config.model_name,
                'embedding_dim': self.config.embedding_dim,
                'feature_dim': getattr(self.config, 'feature_dim', 1024),
                'num_classes': self.num_classes,
            }
        }

        path = os.path.join(self.config.output_dir, f'checkpoint_epoch_{epoch}.pth')
        torch.save(checkpoint, path)
        logger.info(f"Saved checkpoint: {path}")

        if is_best:
            best_path = os.path.join(self.config.output_dir, 'best_model.pth')
            torch.save(checkpoint, best_path)
            logger.info(f"Saved best model: {best_path}")

    def export_model(self):
        """导出推理用模型"""
        best_path = os.path.join(self.config.output_dir, 'best_model.pth')
        if os.path.exists(best_path):
            checkpoint = torch.load(best_path, map_location=self.device)
            self.model.load_state_dict(checkpoint['model_state_dict'])

        self.model.eval()
        export_path = os.path.join(self.config.output_dir, 'dog_feature_extractor.pth')
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'config': {
                'model_name': self.config.model_name,
                'embedding_dim': self.config.embedding_dim,
                'feature_dim': getattr(self.config, 'feature_dim', 1024),
            }
        }, export_path)
        logger.info(f"Exported model: {export_path}")

    # ==================== 主训练循环 ====================

    def train(self):
        """完整训练流程"""
        logger.info("=" * 80)
        logger.info("开始训练 - 新架构: ConvNeXt-Base + ArcFace")
        logger.info("=" * 80)

        if self.resume_from_path:
            logger.info(f"📦 训练模型来源: {self.resume_from_path}")
        else:
            logger.info(f"📦 训练模型来源: 从头开始（预训练 {self.config.model_name}）")

        logger.info(f"💾 模型输出目录: {os.path.abspath(self.config.output_dir)}")
        logger.info(f"📊 训练配置:")
        logger.info(f"   Backbone: {self.config.model_name}")
        logger.info(f"   嵌入维度: {self.config.embedding_dim}")
        logger.info(f"   损失函数: {self.loss_type}")
        logger.info(f"   类别数: {self.num_classes}")
        logger.info(f"   训练轮次: epoch {self.start_epoch} → {self.config.num_epochs}")
        logger.info(f"   批次大小: {self.config.batch_size} (梯度累积: {self.gradient_accumulation_steps})")
        logger.info(f"   学习率: {self.config.learning_rate}")
        logger.info(f"   Backbone 冻结: {self.backbone_frozen} (epoch {self.unfreeze_epoch} 解冻)")
        logger.info("=" * 80)

        if self.device.type == 'cuda':
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()

        # 选择训练函数
        if self.loss_type == "arcface":
            train_fn = self.train_epoch_arcface
        elif self.loss_type == "triplet":
            train_fn = self.train_epoch_triplet
        elif self.loss_type == "combined":
            train_fn = self.train_epoch_combined
        else:
            raise ValueError(f"未知 loss_type: {self.loss_type}")

        for epoch in range(self.start_epoch, self.config.num_epochs + 1):
            # Backbone 解冻策略
            if self.backbone_frozen and epoch >= self.unfreeze_epoch:
                self.model.unfreeze_backbone()
                self.backbone_frozen = False
                # 重建优化器以包含 backbone 参数
                self.optimizer = self._create_optimizer()
                logger.info(f"Epoch {epoch}: Backbone 已解冻，开始全模型训练")

            # 训练
            train_loss = train_fn(epoch)
            logger.info(f"Epoch {epoch}, Train Loss: {train_loss:.4f}")

            # 更新学习率
            self.scheduler.step()

            # 评估
            if epoch % self.config.eval_every_epochs == 0:
                recall_at_1 = self.evaluate()

                is_best = recall_at_1 > self.best_recall_at_1
                if is_best:
                    self.best_recall_at_1 = recall_at_1
                    self.best_epoch = epoch
                    self.best_train_loss = train_loss
                    self.patience_counter = 0
                    logger.info(f"★ 新的最佳 Recall@1: {recall_at_1:.4f} (epoch {epoch})")
                else:
                    self.patience_counter += 1
                    if self.patience_counter >= self.patience:
                        logger.info(f"Early stopping: Recall@1 连续 {self.patience} 个 epoch 未提升")
                        break

                if epoch % self.config.save_every_epochs == 0 or is_best:
                    self.save_checkpoint(epoch, train_loss, is_best)

        logger.info(f"训练完成. Best epoch: {self.best_epoch}, Best Recall@1: {self.best_recall_at_1:.4f}")

        if self.device.type == 'cuda':
            peak = torch.cuda.max_memory_allocated() / 1024**3
            logger.info(f"峰值 GPU 内存: {peak:.2f} GB")

        self.export_model()


def main():
    """训练入口"""
    default_config = TrainingConfig()

    parser = argparse.ArgumentParser(
        description="宠物狗重识别训练（ConvNeXt-Base + ArcFace）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('--output_dir', type=str, default=default_config.output_dir)
    parser.add_argument('--batch_size', type=int, default=default_config.batch_size)
    parser.add_argument('--num_epochs', type=int, default=default_config.num_epochs)
    parser.add_argument('--learning_rate', type=float, default=default_config.learning_rate)
    parser.add_argument('--device', type=str, default=default_config.device, choices=['cuda', 'cpu'])
    parser.add_argument('--resume', type=str, default=default_config.resume_from)
    args = parser.parse_args()

    config = TrainingConfig(
        output_dir=args.output_dir,
        batch_size=args.batch_size,
        num_epochs=args.num_epochs,
        learning_rate=args.learning_rate,
        device=args.device,
        resume_from=args.resume if args.resume else default_config.resume_from,
    )

    trainer = Trainer(config)
    trainer.train()


if __name__ == "__main__":
    main()
