from fastapi import APIRouter, HTTPException
from app.services.vector_service import VectorService
from pydantic import BaseModel
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
vector_service = VectorService()


class VectorInsertRequest(BaseModel):
    vectors: List[List[float]]
    registration_ids: List[int]
    dog_ids: List[int]
    collection_type: str = "body"   # "body" | "nose"


class VectorInsertCatRequest(BaseModel):
    """猫只向量插入（与犬只 insert 解耦，使用 cat_id 字段的独立 Milvus collection）"""
    vectors: List[List[float]]
    registration_ids: List[int]
    cat_ids: List[int]
    collection_type: str = "body"


class VectorSearchRequest(BaseModel):
    query_vector: List[float]
    top_k: int = 10
    collection_type: str = "body"   # "body" | "nose"


@router.post("/insert")
async def insert_vectors(request: VectorInsertRequest):
    """
    插入向量

    collection_type: "body" → 主集合, "nose" → 鼻纹集合
    """
    try:
        if len(request.vectors) != len(request.registration_ids) or len(request.vectors) != len(request.dog_ids):
            raise HTTPException(status_code=400, detail="向量、注册ID和犬只ID数量必须一致")

        vector_service.insert(
            vectors=request.vectors,
            registration_ids=request.registration_ids,
            dog_ids=request.dog_ids,
            collection_type=request.collection_type,
        )

        return {
            "code": 200,
            "message": "向量插入成功",
            "data": {
                "count": len(request.vectors),
                "collection_type": request.collection_type,
            }
        }
    except Exception as e:
        logger.error(f"向量插入失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"向量插入失败: {str(e)}")


@router.post("/cat/insert")
async def insert_cat_vectors(request: VectorInsertCatRequest):
    """插入猫只向量（独立 collection，字段 cat_id）"""
    try:
        if len(request.vectors) != len(request.registration_ids) or len(request.vectors) != len(request.cat_ids):
            raise HTTPException(status_code=400, detail="向量、注册ID和猫只ID数量必须一致")

        vector_service.insert_cat(
            vectors=request.vectors,
            registration_ids=request.registration_ids,
            cat_ids=request.cat_ids,
            collection_type=request.collection_type,
        )

        return {
            "code": 200,
            "message": "猫向量插入成功",
            "data": {
                "count": len(request.vectors),
                "collection_type": request.collection_type,
            },
        }
    except Exception as e:
        logger.error(f"猫向量插入失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"猫向量插入失败: {str(e)}")


@router.delete("/dog/{dog_id}")
async def delete_dog_vectors(dog_id: int):
    """按 dog_id 从犬整体与鼻纹集合中删除全部向量。"""
    if dog_id <= 0:
        raise HTTPException(status_code=400, detail="dog_id 必须为正整数")
    try:
        data = vector_service.delete_dog_vectors(dog_id)
        return {"code": 200, "message": "犬只向量删除成功", "data": data}
    except Exception as e:
        logger.error(f"犬只向量删除失败: dog_id={dog_id}, error={e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"犬只向量删除失败: {str(e)}")


@router.delete("/cat/{cat_id}")
async def delete_cat_vectors(cat_id: int):
    """按 cat_id 从猫整体与局部集合中删除全部向量。"""
    if cat_id <= 0:
        raise HTTPException(status_code=400, detail="cat_id 必须为正整数")
    try:
        data = vector_service.delete_cat_vectors(cat_id)
        return {"code": 200, "message": "猫只向量删除成功", "data": data}
    except Exception as e:
        logger.error(f"猫只向量删除失败: cat_id={cat_id}, error={e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"猫只向量删除失败: {str(e)}")


@router.post("/search")
async def search_vectors(request: VectorSearchRequest):
    """
    搜索相似向量

    collection_type: "body" | "nose"
    """
    try:
        results = vector_service.search(
            request.query_vector,
            request.top_k,
            collection_type=request.collection_type,
        )

        return {
            "code": 200,
            "message": "搜索成功",
            "data": {
                "results": results,
                "count": len(results),
                "collection_type": request.collection_type,
            }
        }
    except Exception as e:
        logger.error(f"向量搜索失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"向量搜索失败: {str(e)}")
