#!/bin/bash
# 优化的训练启动脚本（针对 6GB 专用显存 + 共享系统内存）
# 自动配置最佳参数

echo "========================================"
echo "狗狗特征提取模型训练（优化配置）"
echo "========================================"
echo ""

# 检查 GPU
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
if [ $? -ne 0 ]; then
    echo "错误: 无法导入 torch"
    exit 1
fi

echo ""
echo "使用优化配置启动训练..."
echo "- batch_size: 8"
echo "- gradient_accumulation_steps: 4"
echo "- 有效 batch_size: 32"
echo "- num_workers: 2"
echo ""

python -m training.train \
    --data_root D:\datasets\stanford_dogs \
    --output_dir D:\models\dog_vit_finetuned \
    --batch_size 8 \
    --gradient_accumulation_steps 4 \
    --num_epochs 50 \
    --learning_rate 1e-4 \
    --num_workers 2

if [ $? -ne 0 ]; then
    echo ""
    echo "训练出错！"
    exit 1
fi

echo ""
echo "训练完成！"
