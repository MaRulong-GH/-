from pydantic_core.core_schema import none_schema
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "Dog Identification AI Service"
    DEBUG: bool = False
    
    # 模型配置（切换模型时需同时改 USE_FINETUNED_MODEL + FEATURE_DIM，见 .env.example 或 配置说明.md）
    MODEL_NAME: str = "vit"
    # MODEL_PATH: Optional[str] = None  # 预训练 ViT 路径，仅当 USE_FINETUNED_MODEL=false 时使用
    # # True=使用微调模型(512维)，False=使用预训练ViT(768维)
    # USE_FINETUNED_MODEL: bool = True
    # # 微调模型 .pth 路径，仅当 USE_FINETUNED_MODEL=true 时使用
    # FINETUNED_MODEL_PATH: Optional[str] = None  # 例如: D:/models/dog_vit_finetuned/dog_feature_extractor.pth
    # # 特征维度：微调模型=512，预训练ViT=768（必须与当前模型一致）
    # FEATURE_DIM: int = 512
    DEVICE: str = "cuda"  # cuda or cpu

    # ===== 模型配置 =====
    # True=使用微调模型, False=使用预训练 ViT
    USE_FINETUNED_MODEL: bool = True
    # 微调模型路径（ConvNeXt 或 ViT 均可，自动识别）
    FINETUNED_MODEL_PATH: Optional[str] = r"D:/models/dog_convnext_arcface/dog_feature_extractor25.pth"
    # 特征维度（必须与模型输出一致）
    FEATURE_DIM: int = 512
    MODEL_PATH: Optional[str] = None  # 预训练 ViT 路径

    # ===== YOLOv8 检测配置 =====
    USE_DETECTION: bool = True         # 是否启用 YOLOv8 狗检测
    YOLO_MODEL: str = "yolov8n.pt"     # YOLOv8 模型（n 最快）
    YOLO_MODEL_PATH: Optional[str] = None  # 本地模型路径（可选）




    # 文件配置
    UPLOAD_DIR: str = "/tmp/uploads"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/jpg"]
    ALLOWED_VIDEO_TYPES: list = ["video/mp4", "video/avi"]
    
    # Milvus配置
    # MILVUS_HOST: str = "192.168.188.128"
    MILVUS_HOST: str = "192.168.24.130"
    MILVUS_PORT: int = 19530
    MILVUS_COLLECTION: str = "dog_features"
    
    # 关键帧提取配置
    KEYFRAME_COUNT: int = 10
    KEYFRAME_MIN_COUNT: int = 5
    KEYFRAME_MAX_COUNT: int = 10
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

