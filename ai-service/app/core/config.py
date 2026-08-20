from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "Dog Identification AI Service"
    DEBUG: bool = False

    DEVICE: str = "cuda"  # cuda or cpu

    # ===== 主模型配置（犬只整体 Re-ID） =====
    USE_FINETUNED_MODEL: bool = True
    FINETUNED_MODEL_PATH: Optional[str] = r"E:/models/dog_convnext_arcface/dog_feature_extractor25.pth"
    FEATURE_DIM: int = 512
    # 微调模型不可用时的 ViT 回退来源：MODEL_PATH 优先，未配置时使用 MODEL_NAME。
    # MODEL_PATH 必须是 Hugging Face 格式的本地模型目录；MODEL_NAME 可以是远程仓库 ID。
    MODEL_NAME: str = "google/vit-base-patch16-224"
    MODEL_PATH: Optional[str] = r"E:\models\vit-base-patch16-224"

    # ===== 鼻纹模型配置 =====
    NOSE_MODEL_ENABLED: bool = True
    NOSE_MODEL_PATH: Optional[str] = r"E:/models/train/best_model.pth"
    NOSE_FEATURE_DIM: int = 512
    NOSE_MILVUS_COLLECTION: str = "dog_nose_features"
    # 鼻纹质量评估阈值
    NOSE_QUALITY_SHARP_THRESHOLD: float = 50.0   # Laplacian 方差，低于此视为模糊
    NOSE_QUALITY_SIZE_MIN: int = 60               # 鼻纹裁剪区域最小边长（像素）
    # 动态融合权重（根据鼻纹质量自动选择）
    NOSE_WEIGHT_CLEAR: float = 0.7     # 鼻纹清晰 → 鼻纹 70% + 整体 30%
    NOSE_WEIGHT_BLURRY: float = 0.3    # 鼻纹模糊 → 整体 70% + 鼻纹 30%
    # NOSE_WEIGHT_NONE = 0.0           # 无鼻纹 → 整体 100%（兜底，代码写死）

    # ===== 猫只整体 Re-ID（与犬主模型路径解耦）=====
    CAT_FINETUNED_MODEL_PATH: Optional[str] = r"E:/models/cat_convnext_arcface_kaggle/best_model.pth"
    CAT_FEATURE_DIM: int = 512
    # 猫侧 YOLO：COCO 15=cat；检测失败时用整图
    CAT_USE_DETECTION: bool = True
    CAT_YOLO_CLASS_ID: int = 15

    # ===== YOLOv8 检测配置 =====
    USE_DETECTION: bool = True
    YOLO_MODEL: str = "yolov8n.pt"
    YOLO_MODEL_PATH: Optional[str] = None

    # 文件配置
    UPLOAD_DIR: str = "/tmp/uploads"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/jpg", "image/webp"]
    ALLOWED_VIDEO_TYPES: list = ["video/mp4", "video/avi"]

    # Milvus配置
    MILVUS_HOST: str = "192.168.0.64"
    MILVUS_PORT: int = 19530
    MILVUS_COLLECTION: str = "dog_features"
    # 猫只独立集合（与犬只 Milvus 完全解耦；字段为 cat_id）
    MILVUS_CAT_COLLECTION: str = "cat_features"
    # 猫「nose」集合存的是主模型在 NOSE 裁剪下的向量，与 NOSE_MODEL_PATH（犬鼻纹）无关
    MILVUS_CAT_NOSE_COLLECTION: str = "cat_nose_features"

    # 关键帧提取配置
    KEYFRAME_COUNT: int = 10
    KEYFRAME_MIN_COUNT: int = 5
    KEYFRAME_MAX_COUNT: int = 10

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

