"""
训练脚本：使用 Stanford Dogs Dataset 微调 ViT 模型

配置说明：
    - 所有训练配置都在 training/config.py 中定义
    - 直接运行 train.py 会使用 config.py 中的所有配置
    - 命令行参数仅作为可选覆盖，用于临时调整部分参数
    
使用方式：
    1. 推荐：在 config.py 中配置所有参数，然后直接运行 train.py
    2. 可选：通过命令行参数临时覆盖部分配置
"""
import os
import sys
import argparse
import logging
from datetime import datetime
from tqdm import tqdm
import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import CosineAnnealingLR, LinearLR, SequentialLR
from torch.amp import GradScaler, autocast

# 添加项目路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import TrainingConfig
from dataset import create_dataloaders, StanfordDogsDataset, get_transforms
from model import DogFeatureExtractor, TripletLoss, ArcFaceLoss, CombinedLoss

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Trainer:
    """训练器"""
    
    def __init__(self, config: TrainingConfig):
        self.config = config
        
        # GPU 检测和配置
        self.device = self._setup_device(config.device)
        self._print_gpu_info()
        
        # 根据 GPU 显存自动调整 batch_size 和梯度累积
        if self.device.type == 'cuda':
            self.config.batch_size = self._auto_adjust_batch_size(config.batch_size)
            # 确保梯度累积步数已设置
            self.gradient_accumulation_steps = self.config.gradient_accumulation_steps
        
        # 创建输出目录
        os.makedirs(config.output_dir, exist_ok=True)
        
        # 创建数据加载器
        logger.info("Creating data loaders...")
        self.train_loader, self.test_loader = create_dataloaders(
            data_root=config.data_root,
            batch_size=self.config.batch_size,  # 使用调整后的 batch_size
            image_size=config.image_size,
            num_workers=config.num_workers,
            use_triplet=True,
            use_gpu=(self.device.type == 'cuda'),
            use_strong_augmentation=getattr(config, 'use_strong_augmentation', False),
            dataset_name=getattr(config, 'dataset_name', 'stanford_dogs'),
            stanford_dogs_root=getattr(config, 'stanford_dogs_root', None)
        )
        
        # 获取类别数量
        train_dataset = self.train_loader.dataset.base_dataset
        self.num_classes = len(train_dataset.classes)
        logger.info(f"Number of classes: {self.num_classes}")
        
        # 创建模型
        logger.info("Creating model...")
        self.model = DogFeatureExtractor(
            model_name=config.model_name,
            pretrained=config.pretrained,
            feature_dim=config.feature_dim,
            embedding_dim=config.embedding_dim
        ).to(self.device)
        
        # 创建损失函数
        self.criterion = TripletLoss(margin=config.margin)
        
        # 创建优化器
        self.optimizer = optim.AdamW(
            self.model.parameters(),
            lr=config.learning_rate,
            weight_decay=config.weight_decay
        )
        
        # 梯度累积步数（用于小显存配置）
        # 确保在自动调整后使用正确的值
        self.gradient_accumulation_steps = self.config.gradient_accumulation_steps
        logger.info(f""
                    f"梯度累积步数: {self.gradient_accumulation_steps}")
        
        # 学习率调度器
        warmup_scheduler = LinearLR(
            self.optimizer,
            start_factor=0.1,
            total_iters=config.warmup_epochs
        )
        main_scheduler = CosineAnnealingLR(
            self.optimizer,
            T_max=config.num_epochs - config.warmup_epochs
        )
        self.scheduler = SequentialLR(
            self.optimizer,
            schedulers=[warmup_scheduler, main_scheduler],
            milestones=[config.warmup_epochs]
        )
        
        # 混合精度训练
        self.scaler = GradScaler('cuda') if self.device.type == 'cuda' else GradScaler('cpu')
        
        # 记录最佳模型（按验证 Recall@1，越高越好）
        self.best_recall_at_1 = 0.0
        self.best_epoch = 0
        self.best_train_loss = float('inf')
        # 早停：验证 Recall@1 连续不提升的 epoch 数
        self.patience = getattr(config, 'early_stop_patience', 10)
        self.patience_counter = 0
        # 从 checkpoint 继续训练时的起始 epoch
        self.start_epoch = 1

        # 从 checkpoint 恢复（在第一轮基础上继续训练）
        self.resume_from_path = None
        if getattr(config, 'resume_from', None) and os.path.isfile(config.resume_from):
            self.resume_from_path = config.resume_from
            self._load_checkpoint(config.resume_from)
    
    def _load_checkpoint(self, path: str):
        """从 checkpoint 恢复模型、优化器、调度器及最佳指标，用于继续训练"""
        logger.info(f"从 checkpoint 恢复: {path}")
        checkpoint = torch.load(path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'], strict=True)
        if 'optimizer_state_dict' in checkpoint and checkpoint['optimizer_state_dict'] is not None:
            try:
                self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
            except Exception as e:
                logger.warning(f"恢复优化器状态失败，使用新优化器: {e}")
        if 'scheduler_state_dict' in checkpoint and checkpoint['scheduler_state_dict'] is not None:
            try:
                self.scheduler.load_state_dict(checkpoint['scheduler_state_dict'])
            except Exception as e:
                logger.warning(f"恢复学习率调度器失败，使用新调度器: {e}")
        self.start_epoch = checkpoint['epoch'] + 1
        self.best_recall_at_1 = checkpoint.get('recall_at_1') or 0.0
        self.best_epoch = checkpoint['epoch']
        self.best_train_loss = checkpoint.get('loss', float('inf'))
        logger.info(f"已恢复至 epoch {checkpoint['epoch']}，将从 epoch {self.start_epoch} 继续训练，当前最佳 Recall@1: {self.best_recall_at_1:.4f}")

    def _setup_device(self, preferred_device: str) -> torch.device:
        """设置训练设备，优先使用 GPU"""
        if preferred_device.lower() == 'cuda' and torch.cuda.is_available():
            device = torch.device('cuda')
            # 设置当前 GPU（如果有多个 GPU）
            if torch.cuda.device_count() > 1:
                logger.info(f"检测到 {torch.cuda.device_count()} 个 GPU，使用 GPU 0")
            torch.cuda.set_device(0)
            # 启用 cuDNN 自动调优以获得最佳性能
            torch.backends.cudnn.benchmark = True
            # 启用 TensorFloat-32 (TF32) 以获得更快训练（Ampere+ GPU）
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.backends.cudnn.allow_tf32 = True
            return device
        elif torch.cuda.is_available():
            logger.warning(f"配置要求 {preferred_device}，但 CUDA 可用，自动切换到 GPU")
            device = torch.device('cuda')
            torch.backends.cudnn.benchmark = True
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.backends.cudnn.allow_tf32 = True
            return device
        else:
            logger.warning("CUDA 不可用，使用 CPU 训练（速度会很慢）")
            return torch.device('cpu')
    
    def _print_gpu_info(self):
        """打印 GPU 信息"""
        if self.device.type == 'cuda':
            gpu_name = torch.cuda.get_device_name(0)
            gpu_props = torch.cuda.get_device_properties(0)
            gpu_memory_total = gpu_props.total_memory / 1024**3  # GB
            gpu_count = torch.cuda.device_count()
            cuda_version = torch.version.cuda
            
            # 尝试获取专用显存和共享显存信息
            try:
                # 获取当前显存使用情况
                memory_allocated = torch.cuda.memory_allocated() / 1024**3
                memory_reserved = torch.cuda.memory_reserved() / 1024**3
                memory_total = torch.cuda.get_device_properties(0).total_memory / 1024**3
                
                # 检测是否为共享显存配置（通常专用显存 < 8GB 且 total_memory 较大）
                is_shared_memory = memory_total > 8 and memory_total < 12
                
            except Exception:
                memory_allocated = 0
                memory_reserved = 0
                is_shared_memory = False
            
            logger.info("=" * 60)
            logger.info("GPU 信息:")
            logger.info(f"  设备数量: {gpu_count}")
            logger.info(f"  当前设备: {gpu_name}")
            logger.info(f"  总显存: {gpu_memory_total:.2f} GB")
            if is_shared_memory or gpu_memory_total < 8:
                logger.info(f"  ⚠️  检测到较小专用显存或共享显存配置")
                logger.info(f"  建议使用较小的 batch_size 和梯度累积")
            logger.info(f"  当前使用: {memory_allocated:.2f} GB / {memory_reserved:.2f} GB")
            logger.info(f"  CUDA 版本: {cuda_version}")
            logger.info(f"  cuDNN 版本: {torch.backends.cudnn.version()}")
            logger.info(f"  TF32 已启用: {torch.backends.cuda.matmul.allow_tf32}")
            logger.info("=" * 60)
        else:
            logger.info("=" * 60)
            logger.info("使用 CPU 训练")
            logger.info("=" * 60)
    
    def _auto_adjust_batch_size(self, initial_batch_size: int) -> int:
        """根据 GPU 显存自动调整 batch_size"""
        if self.device.type != 'cuda':
            return initial_batch_size
        
        try:
            # 获取 GPU 显存信息
            gpu_props = torch.cuda.get_device_properties(0)
            gpu_memory_total = gpu_props.total_memory / 1024**3  # GB
            
            # 检测是否为共享显存配置（6GB 专用 + 共享系统内存）
            # 通常 total_memory 会显示较大的值，但实际可用专用显存较小
            is_shared_memory_config = False
            
            # 尝试通过实际分配来检测专用显存限制
            try:
                # 测试分配 6GB 内存
                test_tensor = torch.zeros(1024, 1024, 1536, device=self.device, dtype=torch.float32)  # ~6GB
                del test_tensor
                torch.cuda.empty_cache()
                # 如果能分配 6GB，说明专用显存 >= 6GB
                # 如果 total_memory 远大于 8GB，可能是共享显存配置
                if gpu_memory_total > 15 and gpu_memory_total < 25:
                    is_shared_memory_config = True
            except RuntimeError:
                # 如果分配失败，说明专用显存 < 6GB
                is_shared_memory_config = True
            
            # 根据显存配置调整 batch_size
            if is_shared_memory_config or gpu_memory_total < 8:
                # 6GB 专用显存配置：使用较小的 batch_size
                # 共享显存速度较慢，建议使用小 batch + 梯度累积
                recommended_batch_size = max(initial_batch_size // 4, 8)
                # 自动启用梯度累积以模拟更大的有效 batch_size
                if self.config.gradient_accumulation_steps == 1:
                    self.config.gradient_accumulation_steps = 4
                    logger.info(f"检测到共享显存配置或小显存 GPU ({gpu_memory_total:.1f} GB)")
                    logger.info(f"  自动启用梯度累积: {self.config.gradient_accumulation_steps} 步")
                    logger.info(f"  有效 batch_size: {recommended_batch_size * self.config.gradient_accumulation_steps}")
                else:
                    logger.info(f"检测到共享显存配置或小显存 GPU ({gpu_memory_total:.1f} GB)")
                    logger.info(f"  使用梯度累积: {self.config.gradient_accumulation_steps} 步")
            elif gpu_memory_total >= 24:  # RTX 3090, A6000 等
                recommended_batch_size = min(initial_batch_size * 2, 64)
            elif gpu_memory_total >= 12:  # RTX 3060 Ti, RTX 3070 等
                recommended_batch_size = initial_batch_size
            elif gpu_memory_total >= 8:  # RTX 3060, RTX 2060 等
                recommended_batch_size = max(initial_batch_size // 2, 16)
            else:  # < 8GB
                recommended_batch_size = max(initial_batch_size // 2, 8)
            
            if recommended_batch_size != initial_batch_size:
                logger.info(f"根据 GPU 显存 ({gpu_memory_total:.1f} GB) 自动调整 batch_size: {initial_batch_size} -> {recommended_batch_size}")
                if is_shared_memory_config:
                    logger.info(f"  提示: 如果训练时出现 OOM，请进一步减小 batch_size 或使用梯度累积")
            
            return recommended_batch_size
        except Exception as e:
            logger.warning(f"无法自动调整 batch_size: {e}，使用原始值 {initial_batch_size}")
            return initial_batch_size
    
    def train_epoch(self, epoch: int) -> float:
        """训练一个 epoch"""
        self.model.train()
        total_loss = 0.0
        num_batches = 0
        
        # 梯度累积相关
        accumulation_steps = self.gradient_accumulation_steps
        effective_batch_size = self.config.batch_size * accumulation_steps
        
        pbar = tqdm(self.train_loader, desc=f"Epoch {epoch} (eff_batch={effective_batch_size})")
        
        # 只在第一个 batch 或累积完成时清零梯度
        self.optimizer.zero_grad()
        for batch_idx, (anchor, positive, negative, labels) in enumerate(pbar):
            # 移动数据到设备（使用非阻塞传输如果启用 pin_memory）
            if self.device.type == 'cuda':
                anchor = anchor.to(self.device, non_blocking=True)
                positive = positive.to(self.device, non_blocking=True)
                negative = negative.to(self.device, non_blocking=True)
            else:
                anchor = anchor.to(self.device)
                positive = positive.to(self.device)
                negative = negative.to(self.device)
            
            # 前向传播（混合精度）
            with autocast('cuda' if self.device.type == 'cuda' else 'cpu'):
                anchor_emb = self.model(anchor)
                positive_emb = self.model(positive)
                negative_emb = self.model(negative)
                
                # 损失除以累积步数，使梯度累积后的平均损失正确
                loss = self.criterion(anchor_emb, positive_emb, negative_emb) / self.gradient_accumulation_steps
            
            # 反向传播（累积梯度）
            self.scaler.scale(loss).backward()
            
            total_loss += loss.item() * self.gradient_accumulation_steps  # 恢复原始损失值用于记录
            
            # 每 accumulation_steps 步更新一次参数
            if (batch_idx + 1) % self.gradient_accumulation_steps == 0:
                # 梯度裁剪（可选，防止梯度爆炸）
                self.scaler.unscale_(self.optimizer)
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                
                # 更新参数
                self.scaler.step(self.optimizer)
                self.scaler.update()
                self.optimizer.zero_grad()
                
                num_batches += 1
            
            # 更新进度条
            current_loss = total_loss / max(num_batches, 1)
            # 显示梯度累积进度（1-based）
            acc_current = ((batch_idx + 1) % accumulation_steps) or accumulation_steps
            pbar.set_postfix({
                'loss': f'{current_loss:.4f}',
                'lr': f'{self.optimizer.param_groups[0]["lr"]:.6f}',
                'acc': f'{acc_current}/{accumulation_steps}'
            })
            
            # 定期记录
            if (batch_idx + 1) % (self.config.log_every_steps * accumulation_steps) == 0:
                log_msg = f"Step {batch_idx + 1}, Loss: {current_loss:.4f}"
                if self.device.type == 'cuda':
                    # 显示 GPU 内存使用情况
                    memory_allocated = torch.cuda.memory_allocated() / 1024**3  # GB
                    memory_reserved = torch.cuda.memory_reserved() / 1024**3  # GB
                    log_msg += f", GPU Memory: {memory_allocated:.2f}/{memory_reserved:.2f} GB"
                logger.debug(log_msg)
        
        # 处理最后一个不完整的累积批次
        if (batch_idx + 1) % accumulation_steps != 0:
            self.scaler.unscale_(self.optimizer)
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            self.scaler.step(self.optimizer)
            self.scaler.update()
            self.optimizer.zero_grad()
            num_batches += 1
        
        avg_loss = total_loss / max(num_batches, 1)
        return avg_loss
    
    @torch.no_grad()
    def evaluate(self) -> float:
        """评估模型"""
        self.model.eval()
        
        # 提取所有测试样本的特征
        all_features = []
        all_labels = []
        
        for images, labels in tqdm(self.test_loader, desc="Evaluating"):
            # 使用非阻塞传输（如果启用 pin_memory）
            if self.device.type == 'cuda':
                images = images.to(self.device, non_blocking=True)
            else:
                images = images.to(self.device)
            features = self.model.extract_features(images)
            
            all_features.append(features.cpu())
            all_labels.append(labels)
        
        all_features = torch.cat(all_features, dim=0)
        all_labels = torch.cat(all_labels, dim=0)
        
        # 计算 Recall@K
        recall_at_1 = self._compute_recall_at_k(all_features, all_labels, k=1)
        recall_at_5 = self._compute_recall_at_k(all_features, all_labels, k=5)
        recall_at_10 = self._compute_recall_at_k(all_features, all_labels, k=10)
        
        logger.info(f"Recall@1: {recall_at_1:.4f}, Recall@5: {recall_at_5:.4f}, Recall@10: {recall_at_10:.4f}")
        
        return recall_at_1
    
    def _compute_recall_at_k(
        self,
        features: torch.Tensor,
        labels: torch.Tensor,
        k: int = 1
    ) -> float:
        """计算 Recall@K"""
        # 计算相似度矩阵
        similarity = torch.mm(features, features.t())
        
        # 排除自身
        similarity.fill_diagonal_(-float('inf'))
        
        # 获取 top-k 索引
        _, indices = similarity.topk(k, dim=1)
        
        # 计算 recall
        correct = 0
        for i in range(len(labels)):
            # 检查 top-k 中是否有同类样本
            query_label = labels[i]
            retrieved_labels = labels[indices[i]]
            if query_label in retrieved_labels:
                correct += 1
        
        return correct / len(labels)
    
    def save_checkpoint(self, epoch: int, loss: float, is_best: bool = False):
        """保存检查点"""
        checkpoint = {
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict(),
            'loss': loss,
            'recall_at_1': getattr(self, 'best_recall_at_1', None),
            'config': {
                'model_name': self.config.model_name,
                'embedding_dim': self.config.embedding_dim,
                'feature_dim': self.config.feature_dim,
                'num_classes': self.num_classes
            }
        }
        
        # 保存最新检查点
        checkpoint_path = os.path.join(
            self.config.output_dir,
            f'checkpoint_epoch_{epoch}.pth'
        )
        torch.save(checkpoint, checkpoint_path)
        logger.info(f"Saved checkpoint: {checkpoint_path}")
        
        # 保存最佳模型
        if is_best:
            best_path = os.path.join(self.config.output_dir, 'best_model.pth')
            torch.save(checkpoint, best_path)
            logger.info(f"Saved best model: {best_path}")
    
    def train(self):
        """完整训练流程"""
        logger.info("=" * 80)
        logger.info("开始训练")
        logger.info("=" * 80)
        
        # 打印本次训练的模型来源
        if self.resume_from_path:
            logger.info(f"📦 训练模型来源: {self.resume_from_path}")
            logger.info(f"   从 checkpoint 恢复，继续训练")
        else:
            logger.info(f"📦 训练模型来源: 从头开始训练（使用预训练 {self.config.model_name}）")
        
        # 打印输出目录
        logger.info(f"💾 模型输出目录: {os.path.abspath(self.config.output_dir)}")
        logger.info(f"   所有 checkpoint 和 best_model.pth 将保存到此目录")
        
        # 打印训练配置摘要
        logger.info(f"📊 训练配置:")
        logger.info(f"   基础模型: {self.config.model_name}")
        logger.info(f"   特征维度: {self.config.feature_dim} → 嵌入维度: {self.config.embedding_dim}")
        logger.info(f"   训练轮次: epoch {self.start_epoch} 到 epoch {self.config.num_epochs} (共 {self.config.num_epochs - self.start_epoch + 1} 个 epoch)")
        logger.info(f"   批次大小: {self.config.batch_size} (梯度累积: {self.gradient_accumulation_steps} 步)")
        logger.info(f"   学习率: {self.config.learning_rate}")
        logger.info("=" * 80)
        
        # GPU 训练前清理缓存
        if self.device.type == 'cuda':
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()
            logger.info("已清理 GPU 缓存")
        
        for epoch in range(self.start_epoch, self.config.num_epochs + 1):
            # 训练
            train_loss = self.train_epoch(epoch)
            logger.info(f"Epoch {epoch}, Train Loss: {train_loss:.4f}")
            
            # 更新学习率
            self.scheduler.step()
            
            # 评估
            if epoch % self.config.eval_every_epochs == 0:
                recall_at_1 = self.evaluate()
                
                # 按验证 Recall@1 选最佳模型（越高越好），避免过拟合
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
                        logger.info(f"Early stopping: Recall@1 连续 {self.patience} 个 epoch 未提升，停止训练")
                        break
                
                # 保存检查点
                if epoch % self.config.save_every_epochs == 0 or is_best:
                    self.save_checkpoint(epoch, train_loss, is_best)
        
        logger.info(f"Training completed. Best epoch: {self.best_epoch}, Best Recall@1: {self.best_recall_at_1:.4f}, Best train loss: {self.best_train_loss:.4f}")
        
        # 显示最终 GPU 内存统计
        if self.device.type == 'cuda':
            peak_memory = torch.cuda.max_memory_allocated() / 1024**3  # GB
            logger.info(f"峰值 GPU 内存使用: {peak_memory:.2f} GB")
        
        # 导出最终模型
        self.export_model()
    
    def export_model(self):
        """导出用于推理的模型"""
        # 加载最佳检查点
        best_path = os.path.join(self.config.output_dir, 'best_model.pth')
        if os.path.exists(best_path):
            checkpoint = torch.load(best_path, map_location=self.device)
            self.model.load_state_dict(checkpoint['model_state_dict'])
        
        self.model.eval()
        
        # 保存完整模型（用于推理）
        export_path = os.path.join(self.config.output_dir, 'dog_feature_extractor.pth')
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'config': {
                'model_name': self.config.model_name,
                'embedding_dim': self.config.embedding_dim,
                'feature_dim': self.config.feature_dim
            }
        }, export_path)
        
        logger.info(f"Exported model: {export_path}")
        
        # 保存为 Hugging Face 格式（可选）
        hf_path = os.path.join(self.config.output_dir, 'huggingface')
        os.makedirs(hf_path, exist_ok=True)
        
        # 保存 backbone
        self.model.backbone.save_pretrained(hf_path)
        logger.info(f"Exported Hugging Face format: {hf_path}")


def main():
    """
    训练入口函数
    
    所有配置默认从 training/config.py 读取。
    命令行参数仅作为可选覆盖，不传参数时直接使用 config.py 的配置。
    
    使用方式：
        1. 直接运行（推荐）：python training/train.py
           使用 config.py 中的所有配置
        
        2. 命令行覆盖部分参数：
           python training/train.py --num_epochs 100 --learning_rate 5e-5
           只覆盖指定的参数，其他仍使用 config.py 的配置
    """
    # 读取 config.py 的默认配置（这是主要配置源）
    default_config = TrainingConfig()
    
    # 命令行参数（仅作为可选覆盖，默认值都来自 config.py）
    parser = argparse.ArgumentParser(
        description="训练狗狗特征提取模型（所有配置默认从 training/config.py 读取）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  直接运行（使用 config.py 的所有配置）:
    python training/train.py
  
  覆盖部分参数:
    python training/train.py --num_epochs 100 --learning_rate 5e-5
        """
    )
    
    parser.add_argument('--data_root', type=str, default=default_config.data_root,
                        help=f"数据集根目录（默认: {default_config.data_root}）")
    parser.add_argument('--output_dir', type=str, default=default_config.output_dir,
                        help=f"模型输出目录（默认: {default_config.output_dir}）")
    parser.add_argument('--batch_size', type=int, default=default_config.batch_size,
                        help=f"批次大小（默认: {default_config.batch_size}，会根据 GPU 显存自动调整）")
    parser.add_argument('--num_epochs', type=int, default=default_config.num_epochs,
                        help=f"训练轮数（默认: {default_config.num_epochs}）")
    parser.add_argument('--learning_rate', type=float, default=default_config.learning_rate,
                        help=f"学习率（默认: {default_config.learning_rate}）")
    parser.add_argument('--device', type=str, default=default_config.device,
                        choices=['cuda', 'cpu'],
                        help=f"训练设备（默认: {default_config.device}）")
    parser.add_argument('--gradient_accumulation_steps', type=int, 
                        default=default_config.gradient_accumulation_steps,
                        help=f"梯度累积步数（默认: {default_config.gradient_accumulation_steps}）")
    parser.add_argument('--resume', type=str, default=default_config.resume_from,
                        help=f"从 checkpoint 继续训练（默认: {default_config.resume_from or 'None（从头开始）'}）")
    
    args = parser.parse_args()
    
    # 创建配置：命令行参数覆盖 config.py 的默认值
    # 如果命令行未传参数，则使用 config.py 的值
    config = TrainingConfig(
        data_root=args.data_root,
        output_dir=args.output_dir,
        batch_size=args.batch_size,
        num_epochs=args.num_epochs,
        learning_rate=args.learning_rate,
        device=args.device,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        resume_from=args.resume if args.resume else default_config.resume_from
    )
    
    # 创建训练器并开始训练
    trainer = Trainer(config)
    trainer.train()


if __name__ == "__main__":
    main()
