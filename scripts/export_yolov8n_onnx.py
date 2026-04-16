"""
导出 YOLOv8n ONNX 模型（供端侧 ONNX Runtime Mobile 使用）

用法：
    pip install ultralytics
    python scripts/export_yolov8n_onnx.py

输出（按存在目录自动选择）：
    dog-detector/android/assets/yolov8n.onnx   （插件在仓库根时）
    或 app/nativeplugins/dog-detector/android/assets/yolov8n.onnx
"""
import shutil
from pathlib import Path
from ultralytics import YOLO

INPUT_SIZE = 416
MODEL_NAME = "yolov8n.pt"
EXPORT_FORMAT = "onnx"

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _plugin_root() -> Path:
    repo = PROJECT_ROOT / "dog-detector"
    if (repo / "package.json").is_file():
        return repo
    return PROJECT_ROOT / "app" / "nativeplugins" / "dog-detector"


PLUGIN_ROOT = _plugin_root()
ANDROID_ASSETS = PLUGIN_ROOT / "android" / "assets"
IOS_RESOURCES = PLUGIN_ROOT / "ios" / "Resources"

def main():
    print(f"插件目录: {PLUGIN_ROOT}")
    model = YOLO(MODEL_NAME)

    onnx_path = model.export(
        format=EXPORT_FORMAT,
        imgsz=INPUT_SIZE,
        simplify=True,
        opset=13,
        dynamic=False,
    )
    onnx_path = Path(onnx_path)
    print(f"ONNX 导出成功: {onnx_path} ({onnx_path.stat().st_size / 1024 / 1024:.1f} MB)")

    ANDROID_ASSETS.mkdir(parents=True, exist_ok=True)
    IOS_RESOURCES.mkdir(parents=True, exist_ok=True)

    dst_android = ANDROID_ASSETS / "yolov8n.onnx"
    dst_ios = IOS_RESOURCES / "yolov8n.onnx"
    shutil.copy2(onnx_path, dst_android)
    shutil.copy2(onnx_path, dst_ios)
    print(f"已复制到:\n  Android: {dst_android}\n  iOS:     {dst_ios}")


if __name__ == "__main__":
    main()
