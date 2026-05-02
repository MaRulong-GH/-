from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from typing import List, Optional
import numpy as np
from app.services.feature_extractor import FeatureExtractor
from app.services.vector_service import VectorService
from app.core.config import settings

router = APIRouter()

feature_extractor = FeatureExtractor()
vector_service = VectorService()

_cat_feature_extractor = None


def get_cat_feature_extractor():
    """懒加载猫模型，避免犬服务启动时强依赖猫权重文件。"""
    global _cat_feature_extractor
    if _cat_feature_extractor is None:
        from app.services.cat_feature_extractor import CatFeatureExtractor

        _cat_feature_extractor = CatFeatureExtractor()
    return _cat_feature_extractor


@router.post("/extract")
async def extract_features(
    file: UploadFile = File(...),
    type: str = "image",
    vector_type: Optional[str] = Form(default="FRONT"),
):
    """
    犬只特征提取（/extract）

    vector_type:
      NOSE  → 独立鼻纹模型（若启用 NOSE_MODEL）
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


@router.post("/cat/extract")
async def extract_cat_features(
    file: UploadFile = File(...),
    type: str = "image",
    vector_type: Optional[str] = Form(default="FRONT"),
):
    """
    猫只特征向量：仅加载一套 CAT_FINETUNED_MODEL_PATH（与犬 /extract 解耦，无单独鼻纹小模型）。

    vector_type:
      NOSE → 面部/鼻周区域裁剪后，再送入同一猫主模型
      FRONT / SIDE / 其他 → YOLO 猫类裁剪后，送入同一猫主模型
    """
    try:
        if type != "image":
            raise HTTPException(status_code=400, detail="当前仅支持 image")
        if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=400, detail="不支持的图片格式")

        contents = await file.read()
        vt = (vector_type or "FRONT").upper()
        cat_extractor = get_cat_feature_extractor()
        features = await cat_extractor.extract_from_image(contents, vector_type=vt)

        return {
            "code": 200,
            "data": {
                "features": features.tolist(),
                "dim": len(features),
                "vector_type": vector_type,
            },
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"猫特征提取失败: {str(e)}")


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


async def _run_search_fused_cat(file: UploadFile, top_k: int):
    """猫只融合搜索实现（供多个 URL 复用）。"""
    if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="不支持的图片格式")

    contents = await file.read()
    cat_ext = get_cat_feature_extractor()
    body_vector = (await cat_ext.extract_from_image(contents, "FRONT")).tolist()

    nose_vector = None
    nose_quality = "none"
    if settings.NOSE_MODEL_ENABLED and vector_service.cat_nose_collection is not None:
        try:
            nose_np = await cat_ext.extract_from_image(contents, "NOSE")
            nose_vector = nose_np.tolist()
            nose_quality = "clear"
        except Exception:
            nose_vector = None
            nose_quality = "none"

    fused = vector_service.search_fused_cat(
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
            "nose_weight": fused["nose_weight"],
            "body_weight": fused["body_weight"],
        },
    }


@router.post("/search-fused-cat")
async def search_fused_cat_legacy(
    file: UploadFile = File(...),
    top_k: int = Form(default=10),
):
    """
    猫只融合搜索（与 /search-fused 对称）。
    保留此路径以兼容已配置的旧客户端；推荐优先使用 /cat/search-fused。
    """
    try:
        return await _run_search_fused_cat(file, top_k)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"猫融合搜索失败: {str(e)}")


@router.post("/cat/search-fused")
async def search_fused_cat(
    file: UploadFile = File(...),
    top_k: int = Form(default=10),
):
    """
    猫只融合搜索（与 POST /features/cat/extract 同前缀，便于部署与排查 404）。
    """
    try:
        return await _run_search_fused_cat(file, top_k)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"猫融合搜索失败: {str(e)}")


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
