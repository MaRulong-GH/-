"""
YOLOv8 宠物狗检测模块

功能:
  1. 从图片中检测狗的位置（bounding box）
  2. 裁剪出狗的区域，作为后续特征提取的输入
  3. 支持训练时预处理和推理时在线检测

依赖:
  pip install ultralytics

YOLOv8 COCO 类别中 dog = class 16
"""
import os
import logging
from typing import List, Tuple, Optional
from PIL import Image
import numpy as np

logger = logging.getLogger(__name__)

# COCO 数据集中 dog 的类别 ID
DOG_CLASS_ID = 16


class DogDetector:
    """使用 YOLOv8 检测图片中的狗并裁剪"""

    def __init__(
        self,
        model_name: str = "yolov8n.pt",
        confidence: float = 0.3,
        device: str = "cuda",
        model_path: Optional[str] = None,
    ):
        """
        Args:
            model_name: YOLOv8 模型名（n/s/m/l/x，n 最快，x 最准）
                - yolov8n.pt: Nano（最快，适合实时检测）
                - yolov8s.pt: Small（平衡速度和精度）
                - yolov8m.pt: Medium（推荐）
            confidence: 检测置信度阈值
            device: 推理设备
            model_path: 本地模型路径（可选，避免下载）
        """
        from ultralytics import YOLO

        load_path = model_path if model_path and os.path.exists(model_path) else model_name
        self.model = YOLO(load_path)
        self.confidence = confidence
        self.device = device
        logger.info(f"DogDetector 初始化: model={load_path}, confidence={confidence}")

    def detect(self, image: Image.Image) -> List[dict]:
        """
        检测图片中的狗

        Args:
            image: PIL Image

        Returns:
            检测结果列表，每项包含:
                - bbox: (x1, y1, x2, y2) 像素坐标
                - confidence: 置信度
                - area: 面积占比
        """
        results = self.model.predict(
            source=image,
            conf=self.confidence,
            device=self.device,
            classes=[DOG_CLASS_ID],  # 只检测狗
            verbose=False,
        )

        detections = []
        if results and len(results) > 0:
            boxes = results[0].boxes
            img_w, img_h = image.size
            img_area = img_w * img_h

            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0].cpu().numpy())
                box_area = (x2 - x1) * (y2 - y1)

                detections.append({
                    "bbox": (int(x1), int(y1), int(x2), int(y2)),
                    "confidence": conf,
                    "area_ratio": box_area / img_area,
                })

        # 按面积大小排序（优先选最大的狗）
        detections.sort(key=lambda d: d["area_ratio"], reverse=True)
        return detections

    def crop_dog(
        self,
        image: Image.Image,
        padding: float = 0.1,
        min_size: int = 50,
    ) -> Optional[Image.Image]:
        """
        检测并裁剪出最大的一只狗

        Args:
            image: 原始图片
            padding: 边界框扩展比例（0.1 = 扩大 10%）
            min_size: 最小检测尺寸（小于此尺寸的忽略）

        Returns:
            裁剪后的狗图片，如果没检测到返回 None
        """
        detections = self.detect(image)

        if not detections:
            # 没检测到狗，返回原图（可能整张就是狗）
            logger.debug("未检测到狗，返回原图")
            return image

        # 取最大的检测结果
        best = detections[0]
        x1, y1, x2, y2 = best["bbox"]
        w, h = x2 - x1, y2 - y1

        if w < min_size or h < min_size:
            logger.debug(f"检测到的狗太小 ({w}x{h})，返回原图")
            return image

        # 扩展边界框（加 padding）
        img_w, img_h = image.size
        pad_w = int(w * padding)
        pad_h = int(h * padding)
        x1 = max(0, x1 - pad_w)
        y1 = max(0, y1 - pad_h)
        x2 = min(img_w, x2 + pad_w)
        y2 = min(img_h, y2 + pad_h)

        cropped = image.crop((x1, y1, x2, y2))
        logger.debug(
            f"检测到狗: bbox=({x1},{y1},{x2},{y2}), "
            f"conf={best['confidence']:.2f}, size={cropped.size}"
        )
        return cropped

    def crop_dog_from_path(self, image_path: str, **kwargs) -> Optional[Image.Image]:
        """从文件路径加载图片并裁剪"""
        image = Image.open(image_path).convert("RGB")
        return self.crop_dog(image, **kwargs)


def preprocess_dataset(
    input_dir: str,
    output_dir: str,
    model_name: str = "yolov8m.pt",
    confidence: float = 0.3,
    padding: float = 0.1,
    device: str = "cuda",
):
    """
    批量预处理数据集：对所有图片做狗检测 + 裁剪

    Args:
        input_dir: 原始数据集目录（如 D:\\datasets\\dogfacenet）
        output_dir: 输出目录（如 D:\\datasets\\dogfacenet_cropped）
        model_name: YOLOv8 模型
        confidence: 置信度
        padding: 裁剪 padding
        device: 设备
    """
    import shutil
    from tqdm import tqdm

    detector = DogDetector(model_name=model_name, confidence=confidence, device=device)

    os.makedirs(output_dir, exist_ok=True)
    total = 0
    detected = 0
    failed = 0

    # 遍历所有子目录
    for class_name in sorted(os.listdir(input_dir)):
        class_dir = os.path.join(input_dir, class_name)
        if not os.path.isdir(class_dir):
            # 复制非目录文件（如 classes_train.txt）
            src = os.path.join(input_dir, class_name)
            dst = os.path.join(output_dir, class_name)
            if os.path.isfile(src):
                shutil.copy2(src, dst)
            continue

        out_class_dir = os.path.join(output_dir, class_name)
        os.makedirs(out_class_dir, exist_ok=True)

        images = [
            f for f in os.listdir(class_dir)
            if f.lower().endswith((".jpg", ".jpeg", ".png"))
        ]

        for img_name in images:
            total += 1
            img_path = os.path.join(class_dir, img_name)
            out_path = os.path.join(out_class_dir, img_name)

            try:
                image = Image.open(img_path).convert("RGB")
                cropped = detector.crop_dog(image, padding=padding)
                if cropped is not None:
                    cropped.save(out_path, "JPEG", quality=95)
                    detected += 1
                else:
                    image.save(out_path, "JPEG", quality=95)
                    detected += 1
            except Exception as e:
                failed += 1
                logger.warning(f"处理失败: {img_path}, {e}")

    logger.info(
        f"预处理完成: 总计 {total} 张, 成功 {detected} 张, 失败 {failed} 张\n"
        f"输出目录: {output_dir}"
    )
    return {"total": total, "detected": detected, "failed": failed}


if __name__ == "__main__":
    """命令行预处理数据集"""
    import argparse

    parser = argparse.ArgumentParser(description="使用 YOLOv8 预处理数据集（检测并裁剪狗）")
    parser.add_argument("--input", type=str, required=True, help="输入数据集目录")
    parser.add_argument("--output", type=str, required=True, help="输出目录")
    parser.add_argument("--model", type=str, default="yolov8m.pt", help="YOLOv8 模型")
    parser.add_argument("--confidence", type=float, default=0.3, help="检测置信度")
    parser.add_argument("--padding", type=float, default=0.1, help="裁剪 padding")
    parser.add_argument("--device", type=str, default="cuda", help="设备")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    preprocess_dataset(
        input_dir=args.input,
        output_dir=args.output,
        model_name=args.model,
        confidence=args.confidence,
        padding=args.padding,
        device=args.device,
    )
