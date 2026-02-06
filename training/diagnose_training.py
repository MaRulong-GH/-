"""
训练配置诊断脚本
检查当前训练配置是否优化
"""
import torch
import sys
import os

# 添加项目路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import TrainingConfig


def diagnose_config():
    """诊断训练配置"""
    print("=" * 60)
    print("训练配置诊断")
    print("=" * 60)
    
    # 1. GPU 检查
    print("\n1. GPU 环境:")
    cuda_available = torch.cuda.is_available()
    print(f"   CUDA 可用: {cuda_available}")
    
    if cuda_available:
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
        print(f"   GPU 名称: {gpu_name}")
        print(f"   总显存: {gpu_memory:.2f} GB")
        
        # 检测是否为共享显存配置
        is_shared = gpu_memory > 15 and gpu_memory < 25
        if is_shared or gpu_memory < 8:
            print(f"   ⚠️  检测到小显存或共享显存配置")
    
    # 2. 默认配置检查
    print("\n2. 默认配置:")
    config = TrainingConfig()
    print(f"   batch_size: {config.batch_size}")
    print(f"   gradient_accumulation_steps: {config.gradient_accumulation_steps}")
    print(f"   有效 batch_size: {config.batch_size * config.gradient_accumulation_steps}")
    print(f"   num_workers: {config.num_workers}")
    
    # 3. 推荐配置
    print("\n3. 针对您的配置的推荐设置:")
    if cuda_available:
        gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
        
        if gpu_memory > 15 and gpu_memory < 25:  # 共享显存配置
            print("   ✅ 检测到共享显存配置（6GB 专用 + 共享）")
            print("\n   推荐配置:")
            print("   --batch_size 8")
            print("   --gradient_accumulation_steps 4")
            print("   --num_workers 2")
            print("\n   有效 batch_size = 8 × 4 = 32 ✅")
            print("   预期显存使用: 4-5 GB")
        elif gpu_memory >= 24:
            print("   ✅ 大显存 GPU")
            print("\n   推荐配置:")
            print("   --batch_size 32")
            print("   --gradient_accumulation_steps 1")
            print("   --num_workers 4")
        elif gpu_memory >= 12:
            print("   ✅ 中等显存 GPU")
            print("\n   推荐配置:")
            print("   --batch_size 32")
            print("   --gradient_accumulation_steps 1")
            print("   --num_workers 4")
        elif gpu_memory >= 8:
            print("   ⚠️  小显存 GPU")
            print("\n   推荐配置:")
            print("   --batch_size 16")
            print("   --gradient_accumulation_steps 2")
            print("   --num_workers 2")
        else:
            print("   ⚠️  很小显存 GPU")
            print("\n   推荐配置:")
            print("   --batch_size 8")
            print("   --gradient_accumulation_steps 4")
            print("   --num_workers 2")
    else:
        print("   ❌ CUDA 不可用，将使用 CPU（非常慢）")
    
    # 4. 当前问题诊断
    print("\n4. 当前配置问题:")
    if config.gradient_accumulation_steps == 1:
        print("   ⚠️  梯度累积未启用（gradient_accumulation_steps=1）")
        print("   💡 建议: 使用 --gradient_accumulation_steps 4")
    else:
        print(f"   ✅ 梯度累积已启用: {config.gradient_accumulation_steps} 步")
    
    if config.batch_size > 16:
        print(f"   ⚠️  batch_size 较大 ({config.batch_size})，可能不适合小显存")
        print("   💡 建议: 使用 --batch_size 8")
    else:
        print(f"   ✅ batch_size 合适: {config.batch_size}")
    
    # 5. 优化建议
    print("\n5. 优化建议:")
    print("   如果训练速度慢（>30秒/迭代）:")
    print("   1. 减少 num_workers: --num_workers 2")
    print("   2. 确保数据集在 SSD 上")
    print("   3. 检查 GPU 利用率: nvidia-smi -l 1")
    print("   4. 如果 GPU 利用率 < 80%，数据加载是瓶颈")
    
    print("\n" + "=" * 60)
    print("诊断完成")
    print("=" * 60)


if __name__ == "__main__":
    diagnose_config()
