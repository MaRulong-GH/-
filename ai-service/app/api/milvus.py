from fastapi import APIRouter, HTTPException
from app.services.vector_service import VectorService
from pydantic import BaseModel
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
vector_service = VectorService()


class VectorInsertRequest(BaseModel):
    vectors: List[List[float]]
    registration_ids: List[int]
    dog_ids: List[int]


class VectorSearchRequest(BaseModel):
    """向量搜索请求体"""
    query_vector: List[float]
    top_k: int = 10


@router.post("/insert")
async def insert_vectors(request: VectorInsertRequest):
    """
    插入向量到Milvus
    
    Args:
        request: 包含向量、注册ID和犬只ID的请求
    
    Returns:
        插入结果
    """
    try:
        if len(request.vectors) != len(request.registration_ids) or len(request.vectors) != len(request.dog_ids):
            raise HTTPException(status_code=400, detail="向量、注册ID和犬只ID数量必须一致")
        
        vector_service.insert(
            vectors=request.vectors,
            registration_ids=request.registration_ids,
            dog_ids=request.dog_ids
        )
        
        return {
            "code": 200,
            "message": "向量插入成功",
            "data": {
                "count": len(request.vectors)
            }
        }
    except Exception as e:
        logger.error(f"向量插入失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"向量插入失败: {str(e)}")


@router.post("/search")
async def search_vectors(request: VectorSearchRequest):
    """
    搜索相似向量
    
    Args:
        request: 包含查询向量和top_k的请求体
    
    Returns:
        搜索结果
    """
    try:
        results = vector_service.search(request.query_vector, request.top_k)
        
        return {
            "code": 200,
            "message": "搜索成功",
            "data": {
                "results": results,
                "count": len(results)
            }
        }
    except Exception as e:
        logger.error(f"向量搜索失败: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"向量搜索失败: {str(e)}")

