from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "Dog Identification AI Service"
    DEBUG: bool = False
    
    # 模型配置
    MODEL_NAME: str = "vit"  # Vision Transformer
    MODEL_PATH: Optional[str] = None
    FEATURE_DIM: int = 768  # ViT默认特征维度
    DEVICE: str = "cuda"  # cuda or cpu
    
    # 文件配置
    UPLOAD_DIR: str = "/tmp/uploads"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/jpg"]
    ALLOWED_VIDEO_TYPES: list = ["video/mp4", "video/avi"]
    
    # Milvus配置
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

