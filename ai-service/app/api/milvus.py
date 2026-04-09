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
