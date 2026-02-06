"""
检查 CUDA 和 PyTorch 安装情况
"""
import sys

print("=" * 60)
print("CUDA 和 PyTorch 环境检查")
print("=" * 60)

# 1. 检查 PyTorch 版本
print("\n1. PyTorch 信息:")
try:
    import torch
    print(f"   PyTorch 版本: {torch.__version__}")
    print(f"   PyTorch 路径: {torch.__file__}")
except ImportError:
    print("   ❌ PyTorch 未安装")
    sys.exit(1)

# 2. 检查 CUDA 可用性
print("\n2. CUDA 检查:")
cuda_available = torch.cuda.is_available()
print(f"   CUDA 可用: {cuda_available}")

if not cuda_available:
    print("\n   ⚠️  CUDA 不可用！")
    print("\n   可能的原因：")
    print("   1. PyTorch 安装的是 CPU 版本")
    print("   2. CUDA 驱动未安装")
    print("   3. CUDA 版本不匹配")
    
    # 检查 CUDA 版本信息
    print("\n3. CUDA 版本信息:")
    if hasattr(torch.version, 'cuda'):
        cuda_version = torch.version.cuda
        print(f"   PyTorch 编译时的 CUDA 版本: {cuda_version if cuda_version else 'None (CPU版本)'}")
    else:
        print("   PyTorch 是 CPU 版本，不包含 CUDA 支持")
    
    # 检查系统 CUDA
    print("\n4. 系统 CUDA 检查:")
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
        print("   ❌ nvidia-smi 未找到，可能 GPU 驱动未安装")
    except Exception as e:
        print(f"   ⚠️  无法检查: {e}")
    
    print("\n5. 解决方案:")
    print("\n   方案 A: 安装 CUDA 版本的 PyTorch")
    print("   " + "=" * 50)
    print("   访问: https://pytorch.org/get-started/locally/")
    print("   选择您的配置，例如：")
    print("   - PyTorch: 2.10.0")
    print("   - CUDA: 11.8 或 12.1")
    print("\n   安装命令示例（CUDA 11.8）:")
    print("   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
    print("\n   安装命令示例（CUDA 12.1）:")
    print("   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
    
    print("\n   方案 B: 检查 CUDA 驱动")
    print("   " + "=" * 50)
    print("   1. 运行: nvidia-smi")
    print("   2. 查看显示的 CUDA Version")
    print("   3. 安装匹配的 PyTorch CUDA 版本")
    
    print("\n   方案 C: 如果确实没有 GPU")
    print("   " + "=" * 50)
    print("   CPU 训练会非常慢（可能需要数天）")
    print("   建议使用云端 GPU（Google Colab Pro）")
    
else:
    print("   ✅ CUDA 可用！")
    print(f"\n3. GPU 信息:")
    gpu_count = torch.cuda.device_count()
    print(f"   GPU 数量: {gpu_count}")
    
    for i in range(gpu_count):
        props = torch.cuda.get_device_properties(i)
        print(f"\n   GPU {i}:")
        print(f"   名称: {props.name}")
        print(f"   显存: {props.total_memory / 1024**3:.2f} GB")
        print(f"   计算能力: {props.major}.{props.minor}")
    
    print(f"\n4. CUDA 版本:")
    print(f"   CUDA 版本: {torch.version.cuda}")
    if torch.backends.cudnn.is_available():
        print(f"   cuDNN 版本: {torch.backends.cudnn.version()}")
    
    print("\n5. 测试 GPU 计算:")
    try:
        device = torch.device('cuda:0')
        x = torch.randn(1000, 1000).to(device)
        y = torch.randn(1000, 1000).to(device)
        z = torch.mm(x, y)
        print("   ✅ GPU 计算测试成功")
        torch.cuda.empty_cache()
    except Exception as e:
        print(f"   ❌ GPU 计算测试失败: {e}")

print("\n" + "=" * 60)
print("检查完成")
print("=" * 60)
