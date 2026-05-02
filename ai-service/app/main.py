from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import features, video
from app.core.config import settings
from app.core.logging_config import setup_logging
import logging

# 配置日志
setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Dog Identification AI Service",
    description="宠物犬识别AI服务",
    version="1.0.0"
)

@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    logger.info("=" * 50)
    logger.info("AI服务启动中...")
    logger.info(f"主模型: {settings.FINETUNED_MODEL_PATH}, 维度: {settings.FEATURE_DIM}")
    logger.info(f"猫主模型: {settings.CAT_FINETUNED_MODEL_PATH}, 维度: {settings.CAT_FEATURE_DIM}")
    logger.info(f"犬鼻纹模型(NOSE_MODEL): {'启用' if settings.NOSE_MODEL_ENABLED else '禁用'}（仅犬 /extract 与融合犬分支；猫仅一套主模型）")
    if settings.NOSE_MODEL_ENABLED:
        logger.info(f"  路径: {settings.NOSE_MODEL_PATH}, 维度: {settings.NOSE_FEATURE_DIM}")
        logger.info(f"  权重策略: 清晰→鼻纹{settings.NOSE_WEIGHT_CLEAR:.0%}+整体{1-settings.NOSE_WEIGHT_CLEAR:.0%}  "
                     f"模糊→鼻纹{settings.NOSE_WEIGHT_BLURRY:.0%}+整体{1-settings.NOSE_WEIGHT_BLURRY:.0%}  无→整体100%")
    logger.info(f"设备: {settings.DEVICE}")
    logger.info("=" * 50)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(features.router, prefix="/ai/v1/features", tags=["特征提取"])
app.include_router(video.router, prefix="/ai/v1/video", tags=["视频处理"])

# 测试路由
from app.api import test
app.include_router(test.router, prefix="/ai/v1/test", tags=["测试接口"])

# Milvus路由
from app.api import milvus
app.include_router(milvus.router, prefix="/ai/v1/milvus", tags=["向量数据库"])


@app.get("/")
async def root():
    return {
        "service": "Dog Identification AI Service",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

