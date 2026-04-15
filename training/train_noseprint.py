"""
犬鼻纹识别模型训练脚本

数据集: 已裁好的鼻纹 ROI 图片，按狗 ID 分文件夹
        D:\\datasets\\dir_train\\{dog_id}\\*.jpg

模型:   ConvNeXt-Base + ArcFace（与犬只 Re-ID 同架构，权重独立）
输出:   D:\\models\\train\\best_model.pth

用法:
  python training/train_noseprint.py
  python training/train_noseprint.py --batch_size 16 --num_epochs 80
  python training/train_noseprint.py --resume D:\\models\\train\\checkpoint_epoch_20.pth
"""
import os
import sys
import argparse
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import TrainingConfig
from train import Trainer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def make_noseprint_config(**overrides) -> TrainingConfig:
    """构造鼻纹训练专用配置（基于通用 TrainingConfig，覆盖关键项）"""

    cfg = TrainingConfig(
        # ==================== 数据集 ====================
        dataset_name="dogfacenet",                   # 复用 DogFaceNetDataset 加载器（目录结构一致）
        data_root=r"D:\datasets\dir_train",          # 鼻纹数据集根目录

        # ==================== 模型 ====================
        model_name="convnext_base.fb_in22k_ft_in1k", # 与犬只 Re-ID 同 backbone
        pretrained=True,
        feature_dim=1024,
        embedding_dim=512,                           # 输出 512 维，与 Milvus 一致
        dropout=0.35,                                # 每狗仅 4 张，稍增 dropout 防过拟合

        # ==================== 损失 ====================
        loss_type="arcface",
        arcface_scale=30.0,
        arcface_margin=0.5,
        label_smoothing=0.1,

        # ==================== 训练策略 ====================
        batch_size=32,
        num_epochs=60,
        learning_rate=2e-4,
        weight_decay=5e-2,
        warmup_epochs=3,
        gradient_accumulation_steps=1,

        # 鼻纹数据每类仅 4 张 → 先冻结 backbone 防过拟合
        freeze_backbone=True,
        unfreeze_epoch=5,

        # ==================== 数据增强 ====================
        image_size=224,
        use_augmentation=True,
        use_strong_augmentation=True,                # 鼻纹每狗仅 4 张，强增强必开

        # ==================== 输出 ====================
        output_dir=r"D:\models\train",
        save_every_epochs=5,
        resume_from=None,                            # 从头训练，不继承犬只 Re-ID 权重

        # ==================== 设备 ====================
        device="cuda",
        num_workers=4,

        # ==================== 评估 / 早停 ====================
        log_every_steps=50,
        eval_every_epochs=1,
        early_stop_patience=12,                      # 鼻纹数据少，给多一些 patience
    )

    # 命令行参数覆盖
    for k, v in overrides.items():
        if v is not None and hasattr(cfg, k):
            setattr(cfg, k, v)

    return cfg


def main():
    parser = argparse.ArgumentParser(
        description="犬鼻纹识别模型训练（ConvNeXt-Base + ArcFace）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 默认配置
  python training/train_noseprint.py

  # 自定义
  python training/train_noseprint.py --batch_size 16 --num_epochs 80

  # 从检查点恢复
  python training/train_noseprint.py --resume D:\\models\\train\\checkpoint_epoch_20.pth
        """,
    )
    parser.add_argument('--data_root', type=str, default=None, help='鼻纹数据集路径')
    parser.add_argument('--output_dir', type=str, default=None, help='模型输出目录')
    parser.add_argument('--batch_size', type=int, default=None)
    parser.add_argument('--num_epochs', type=int, default=None)
    parser.add_argument('--learning_rate', type=float, default=None)
    parser.add_argument('--embedding_dim', type=int, default=None)
    parser.add_argument('--device', type=str, default=None, choices=['cuda', 'cpu'])
    parser.add_argument('--resume', type=str, default=None, help='从检查点恢复训练')
    args = parser.parse_args()

    overrides = {k: v for k, v in vars(args).items() if k != 'resume' and v is not None}
    if args.resume:
        overrides['resume_from'] = args.resume

    config = make_noseprint_config(**overrides)

    logger.info("=" * 70)
    logger.info("        犬鼻纹识别模型训练")
    logger.info("=" * 70)
    logger.info(f"数据集路径:   {config.data_root}")
    logger.info(f"模型输出目录: {config.output_dir}")
    logger.info(f"Backbone:     {config.model_name}")
    logger.info(f"嵌入维度:     {config.embedding_dim}")
    logger.info(f"损失函数:     {config.loss_type} (s={config.arcface_scale}, m={config.arcface_margin})")
    logger.info(f"训练轮次:     {config.num_epochs}")
    logger.info(f"批次大小:     {config.batch_size}")
    logger.info(f"强增强:       {config.use_strong_augmentation}")
    logger.info(f"冻结策略:     前 {config.unfreeze_epoch} epoch 冻结 backbone")
    if config.resume_from:
        logger.info(f"恢复训练:     {config.resume_from}")
    logger.info("=" * 70)

    trainer = Trainer(config)
    trainer.train()

    logger.info("=" * 70)
    logger.info("训练完成！")
    logger.info(f"最佳模型:  {os.path.join(config.output_dir, 'best_model.pth')}")
    logger.info(f"推理模型:  {os.path.join(config.output_dir, 'dog_feature_extractor.pth')}")
    logger.info("")
    logger.info("后续步骤:")
    logger.info("  1. 在 ai-service/app/core/config.py 中配置 NOSE_MODEL_PATH 指向 best_model.pth")
    logger.info("  2. 在 feature_extractor.py 中增加鼻纹模态分支")
    logger.info("  3. Milvus 中为鼻纹向量建独立 collection 或加 modality 字段")
    logger.info("=" * 70)


if __name__ == "__main__":
    main()
