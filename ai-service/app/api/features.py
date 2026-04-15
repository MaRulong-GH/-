from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from typing import List, Optional
import numpy as np
from app.services.feature_extractor import FeatureExtractor
from app.services.vector_service import VectorService
from app.core.config import settings

router = APIRouter()

feature_extractor = FeatureExtractor()
vector_service = VectorService()


@router.post("/extract")
async def extract_features(
    file: UploadFile = File(...),
    type: str = "image",
    vector_type: Optional[str] = Form(default="FRONT"),
):
    """
    提取特征向量

    vector_type:
      NOSE  → 鼻纹模型
      FRONT / SIDE / 其他 → 主模型
    """
    try:
        if type == "image":
            if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
                raise HTTPException(status_code=400, detail="不支持的图片格式")
        elif type == "video":
            if file.content_type not in settings.ALLOWED_VIDEO_TYPES:
                raise HTTPException(status_code=400, detail="不支持的视频格式")

        contents = await file.read()

        if type == "image":
            vt = (vector_type or "FRONT").upper()
            features = await feature_extractor.extract_from_image(contents, vector_type=vt)
        else:
            features = await feature_extractor.extract_from_video(contents)

        return {
            "code": 200,
            "data": {
                "features": features.tolist(),
                "dim": len(features),
                "vector_type": vector_type,
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"特征提取失败: {str(e)}")


@router.post("/extract-dual")
async def extract_dual_features(
    file: UploadFile = File(...),
):
    """
    双路特征提取 + 鼻纹质量评估
    """
    try:
        if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=400, detail="不支持的图片格式")

        contents = await file.read()
        result = await feature_extractor.extract_dual(contents)

        resp = {
            "body_features": result["body_features"].tolist(),
            "body_dim": len(result["body_features"]),
            "has_nose": result["has_nose"],
            "nose_quality": result.get("nose_quality", "none"),
            "nose_sharpness": result.get("nose_sharpness", 0.0),
            "is_nose_only": result.get("is_nose_only", False),
        }
        if result["has_nose"] and result["nose_features"] is not None:
            resp["nose_features"] = result["nose_features"].tolist()
            resp["nose_dim"] = len(result["nose_features"])

        return {"code": 200, "data": resp}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"双路特征提取失败: {str(e)}")


@router.post("/search-fused")
async def search_fused(
    file: UploadFile = File(...),
    top_k: int = Form(default=10),
):
    """
    智能融合搜索（一站式）

    流程: 上传图片 → 双路提取 → 鼻纹质量评估 → 动态权重融合搜索

    权重策略:
      鼻纹清晰 → 鼻纹 70% + 整体 30%
      鼻纹模糊 → 鼻纹 30% + 整体 70%
      无鼻纹   → 整体 100%
    """
    try:
        if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=400, detail="不支持的图片格式")

        contents = await file.read()

        # 1. 双路提取 + 质量评估
        dual = await feature_extractor.extract_dual(contents)

        body_vector = dual["body_features"].tolist()
        nose_vector = dual["nose_features"].tolist() if dual["has_nose"] else None
        nose_quality = dual.get("nose_quality", "none")

        # 2. 融合搜索（权重由 nose_quality 决定）
        fused = vector_service.search_fused(
            body_vector=body_vector,
            nose_vector=nose_vector,
            nose_quality=nose_quality,
            top_k=top_k,
        )

        return {
            "code": 200,
            "data": {
                "results": fused["results"],
                "count": len(fused["results"]),
                "has_nose": fused["has_nose"],
                "nose_quality": fused.get("nose_quality", nose_quality),
                "nose_sharpness": dual.get("nose_sharpness", 0.0),
                "is_nose_only": dual.get("is_nose_only", False),
                "nose_weight": fused["nose_weight"],
                "body_weight": fused["body_weight"],
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"融合搜索失败: {str(e)}")


@router.post("/fuse")
async def fuse_features(
    features_list: List[List[float]],
    method: str = "average"
):
    """多帧特征融合"""
    try:
        if not features_list:
            raise HTTPException(status_code=400, detail="特征列表为空")

        features_array = np.array(features_list)

        if method == "average":
            fused_features = np.mean(features_array, axis=0)
        elif method == "max":
            fused_features = np.max(features_array, axis=0)
        elif method == "attention":
            fused_features = np.mean(features_array, axis=0)
        else:
            raise HTTPException(status_code=400, detail="不支持的融合方法")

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
