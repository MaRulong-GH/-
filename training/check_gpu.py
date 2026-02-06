"""
GPU 环境检查脚本
用于验证 GPU 是否可用以及训练环境是否正确配置
"""
import sys
import torch


def check_gpu():
    """检查 GPU 环境"""
    print("=" * 60)
    print("GPU 环境检查")
    print("=" * 60)
    
    # 1. PyTorch 版本
    print(f"\n1. PyTorch 版本: {torch.__version__}")
    
    # 2. CUDA 可用性
    cuda_available = torch.cuda.is_available()
    print(f"\n2. CUDA 可用: {cuda_available}")
    
    if not cuda_available:
        print("\n❌ CUDA 不可用！")
        print("\n   可能的原因：")
        print("   1. PyTorch 安装的是 CPU 版本（最常见）")
        print("   2. GPU 驱动未安装或版本不匹配")
        print("   3. CUDA 工具包未安装（通常不需要）")
        
        # 检查 PyTorch 版本信息
        print("\n   当前 PyTorch 信息：")
        if hasattr(torch.version, 'cuda'):
            cuda_version = torch.version.cuda
            if cuda_version:
                print(f"   PyTorch 编译时的 CUDA 版本: {cuda_version}")
                print("   ⚠️  PyTorch 有 CUDA 支持，但运行时不可用")
                print("   💡 可能原因：GPU 驱动版本不匹配")
            else:
                print("   PyTorch 是 CPU 版本（不包含 CUDA 支持）")
                print("   💡 需要安装 CUDA 版本的 PyTorch")
        else:
            print("   PyTorch 是 CPU 版本")
        
        # 检查系统 GPU
        print("\n   系统 GPU 检查：")
        import subprocess
        try:
            result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("   ✅ nvidia-smi 可用，GPU 驱动已安装")
                # 提取 CUDA 版本
                for line in result.stdout.split('\n'):
                    if 'CUDA Version' in line:
                        print(f"   {line.strip()}")
            else:
                print("   ❌ nvidia-smi 不可用")
        except FileNotFoundError:
            print("   ❌ nvidia-smi 未找到")
            print("   💡 可能 GPU 驱动未安装")
        except Exception as e:
            print(f"   ⚠️  无法检查: {e}")
        
        print("\n   📖 详细安装指南：")
        print("   查看文件: training/INSTALL_CUDA_PYTORCH.md")
        print("\n   🚀 快速安装（CUDA 11.8）：")
        print("   pip uninstall torch torchvision torchaudio -y")
        print("   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
        return False
    
    # 3. GPU 信息
    gpu_count = torch.cuda.device_count()
    print(f"\n3. GPU 数量: {gpu_count}")
    
    for i in range(gpu_count):
        print(f"\n   GPU {i}:")
        props = torch.cuda.get_device_properties(i)
        print(f"   名称: {props.name}")
        print(f"   显存: {props.total_memory / 1024**3:.2f} GB")
        print(f"   计算能力: {props.major}.{props.minor}")
    
    # 4. CUDA 版本
    print(f"\n4. CUDA 版本: {torch.version.cuda}")
    
    # 5. cuDNN 版本
    if torch.backends.cudnn.is_available():
        print(f"\n5. cuDNN 版本: {torch.backends.cudnn.version()}")
        print(f"   cuDNN 启用: {torch.backends.cudnn.enabled}")
    else:
        print("\n5. cuDNN: 不可用")
    
    # 6. 性能优化设置
    print("\n6. 性能优化设置:")
    print(f"   cuDNN Benchmark: {torch.backends.cudnn.benchmark}")
    print(f"   TF32 (matmul): {torch.backends.cuda.matmul.allow_tf32}")
    print(f"   TF32 (cuDNN): {torch.backends.cudnn.allow_tf32}")
    
    # 7. 测试 GPU 计算
    print("\n7. GPU 计算测试:")
    try:
        device = torch.device('cuda:0')
        x = torch.randn(1000, 1000).to(device)
        y = torch.randn(1000, 1000).to(device)
        z = torch.mm(x, y)
        print("   ✅ GPU 计算正常")
        
        # 测试显存
        memory_allocated = torch.cuda.memory_allocated() / 1024**3
        print(f"   测试后显存使用: {memory_allocated:.2f} GB")
        
        torch.cuda.empty_cache()
    except Exception as e:
        print(f"   ❌ GPU 计算失败: {e}")
        return False
    
    # 8. 推荐配置
    print("\n8. 推荐训练配置:")
    gpu_memory_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
    
    if gpu_memory_gb >= 24:
        batch_size = 64
        print(f"   Batch Size: {batch_size} (显存充足)")
    elif gpu_memory_gb >= 12:
        batch_size = 32
        print(f"   Batch Size: {batch_size} (标准配置)")
    elif gpu_memory_gb >= 8:
        batch_size = 16
        print(f"   Batch Size: {batch_size} (显存较小)")
    else:
        batch_size = 8
        print(f"   Batch Size: {batch_size} (显存不足，建议升级)")
    
    print(f"   Num Workers: 4-8 (根据 CPU 核心数调整)")
    
    print("\n" + "=" * 60)
    print("✅ GPU 环境检查完成，可以开始训练！")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = check_gpu()
    sys.exit(0 if success else 1)
