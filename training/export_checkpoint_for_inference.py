"""
将训练 checkpoint（如 checkpoint_epoch_1.pth）导出为业务可用的推理模型文件。
导出后的文件可被 AI 服务加载。
"""
import os
import sys
import argparse

# 项目根目录
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import torch


def export_checkpoint(
    checkpoint_path: str,
    output_path: str,
):
    """
    从训练 checkpoint 导出推理用 .pth 文件。
    格式与 dog_feature_extractor.pth 一致，可直接被 AI 服务加载。
    """
    if not os.path.exists(checkpoint_path):
        raise FileNotFoundError(f"Checkpoint 不存在: {checkpoint_path}")

    checkpoint = torch.load(checkpoint_path, map_location="cpu")
    config = checkpoint.get("config", {})

    # 推理只需要 model_state_dict 和 config
    inference_state = {
        "model_state_dict": checkpoint["model_state_dict"],
        "config": {
            "model_name": config.get("model_name", "vit_base_patch16_224"),
            "embedding_dim": config.get("embedding_dim", 512),
            "feature_dim": config.get("feature_dim", 768),
        },
    }

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    torch.save(inference_state, output_path)

    print(f"已导出: {output_path}")
    print(f"  模型: {inference_state['config']['model_name']}")
    print(f"  特征维度: {inference_state['config']['embedding_dim']}")
    return output_path


def main():
    parser = argparse.ArgumentParser(description="导出 checkpoint 为推理用 .pth")
    parser.add_argument(
        "--checkpoint",
        type=str,
        default=r"D:\models\dog_convnext_arcface\checkpoint_epoch_25.pth",
        help="训练 checkpoint 路径（如 checkpoint_epoch_1.pth）",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=r"D:\models\dog_convnext_arcface\dog_feature_extractor25.pth",
        help="输出的推理模型路径（供 AI 服务加载）",
    )
    args = parser.parse_args()

    export_checkpoint(args.checkpoint, args.output)
    print("\n下一步：在 AI 服务中配置使用该模型，参见文档 业务使用微调模型.md")


if __name__ == "__main__":
    main()
