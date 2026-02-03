from fastapi import APIRouter, File, UploadFile, HTTPException
from app.services.feature_extractor import FeatureExtractor
import numpy as np
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
feature_extractor = FeatureExtractor()


@router.post("/extract")
async def test_extract_features(file: UploadFile = File(...)):
    """
    测试接口：提取图片特征
    
    Args:
        file: 上传的图片文件
    
    Returns:
        特征向量信息
    """
    try:
        # 验证文件类型
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="请上传图片文件")
        
        # 读取文件内容
        contents = await file.read()
        
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="文件为空")
        
        # 提取特征
        features = await feature_extractor.extract_from_image(contents)
        
        return {
            "code": 200,
            "message": "特征提取成功",
            "data": {
                "dim": len(features),
                "features": features.tolist(),  # 返回完整特征向量
                "feature_sample": features[:10].tolist(),  # 前10维作为示例
                "file_size": len(contents),
                "file_type": file.content_type
            }
        }
    except Exception as e:
        logger.error(f"特征提取失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"特征提取失败: {str(e)}")


@router.get("/health")
async def test_health():
    """健康检查接口"""
    return {
        "code": 200,
        "status": "healthy",
        "model": "Vision Transformer",
        "device": str(feature_extractor.device)
    }

