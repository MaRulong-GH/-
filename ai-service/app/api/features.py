from fastapi import APIRouter, File, UploadFile, HTTPException
from typing import List
import numpy as np
from app.services.feature_extractor import FeatureExtractor
from app.services.vector_service import VectorService
from app.core.config import settings

router = APIRouter()

# 初始化服务
feature_extractor = FeatureExtractor()
vector_service = VectorService()


@router.post("/extract")
async def extract_features(
    file: UploadFile = File(...),
    type: str = "image"
):
    """
    提取特征向量
    
    Args:
        file: 上传的文件（图片或视频）
        type: 文件类型，image 或 video
    
    Returns:
        特征向量和维度
    """
    try:
        # 验证文件类型
        if type == "image":
            if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
                raise HTTPException(status_code=400, detail="不支持的图片格式")
        elif type == "video":
            if file.content_type not in settings.ALLOWED_VIDEO_TYPES:
                raise HTTPException(status_code=400, detail="不支持的视频格式")
        
        # 读取文件内容
        contents = await file.read()
        
        # 提取特征
        if type == "image":
            features = await feature_extractor.extract_from_image(contents)
        else:
            features = await feature_extractor.extract_from_video(contents)
        
        return {
            "code": 200,
            "data": {
                "features": features.tolist(),
                "dim": len(features)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"特征提取失败: {str(e)}")


@router.post("/fuse")
async def fuse_features(
    features_list: List[List[float]],
    method: str = "average"
):
    """
    多帧特征融合
    
    Args:
        features_list: 特征向量列表
        method: 融合方法，average/attention/max
    
    Returns:
        融合后的特征向量
    """
    try:
        if not features_list:
            raise HTTPException(status_code=400, detail="特征列表为空")
        
        features_array = np.array(features_list)
        
        # 特征融合
        if method == "average":
            fused_features = np.mean(features_array, axis=0)
        elif method == "max":
            fused_features = np.max(features_array, axis=0)
        elif method == "attention":
            # TODO: 实现注意力加权融合
            fused_features = np.mean(features_array, axis=0)
        else:
            raise HTTPException(status_code=400, detail="不支持的融合方法")
        
        # L2归一化
        fused_features = fused_features / (np.linalg.norm(fused_features) + 1e-8)
        
        return {
            "code": 200,
            "data": {
                "fusedFeatures": fused_features.tolist(),
                "dim": len(fused_features),
                "method": method
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"特征融合失败: {str(e)}")

