from pymilvus import connections, Collection, utility, FieldSchema, CollectionSchema, DataType
from app.core.config import settings
import logging
from typing import List

logger = logging.getLogger(__name__)


class VectorService:
    """向量数据库服务"""
    
    def __init__(self):
        self.collection = None
        self._connect()
        self._init_collection()
    
    def _connect(self):
        """连接Milvus"""
        try:
            connections.connect(
                alias="default",
                host=settings.MILVUS_HOST,
                port=settings.MILVUS_PORT
            )
            logger.info(f"Milvus连接成功: {settings.MILVUS_HOST}:{settings.MILVUS_PORT}")
        except Exception as e:
            logger.error(f"Milvus连接失败: {str(e)}")
            raise
    
    def _init_collection(self):
        """初始化Collection"""
        try:
            # 检查Collection是否存在
            if utility.has_collection(settings.MILVUS_COLLECTION):
                self.collection = Collection(settings.MILVUS_COLLECTION)
                logger.info(f"Collection {settings.MILVUS_COLLECTION} 已存在")
            else:
                # 创建Collection
                logger.info(f"创建Collection: {settings.MILVUS_COLLECTION}")
                self._create_collection()
                self.collection = Collection(settings.MILVUS_COLLECTION)
        except Exception as e:
            logger.error(f"Collection初始化失败: {str(e)}")
            raise
    
    def _create_collection(self):
        """创建Collection"""
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=settings.FEATURE_DIM),
            FieldSchema(name="registration_id", dtype=DataType.INT64),
            FieldSchema(name="dog_id", dtype=DataType.INT64),
        ]
        
        schema = CollectionSchema(
            fields=fields,
            description="犬只特征向量集合"
        )
        
        collection = Collection(
            name=settings.MILVUS_COLLECTION,
            schema=schema
        )
        
        # 创建索引
        index_params = {
            "metric_type": "L2",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024}
        }
        
        collection.create_index(
            field_name="vector",
            index_params=index_params
        )
        
        logger.info(f"Collection {settings.MILVUS_COLLECTION} 创建成功")
    
    def insert(self, vectors: List[List[float]], registration_ids: List[int], dog_ids: List[int]):
        """插入向量"""
        if not self.collection:
            raise Exception("Collection未初始化")
        
        try:
            entities = [
                vectors,
                registration_ids,
                dog_ids
            ]
            self.collection.insert(entities)
            self.collection.flush()
            logger.info(f"成功插入 {len(vectors)} 条向量")
        except Exception as e:
            logger.error(f"向量插入失败: {str(e)}")
            raise
    
    def search(self, query_vector: List[float], top_k: int = 10):
        """搜索相似向量"""
        if not self.collection:
            raise Exception("Collection未初始化")
        
        try:
            # 加载Collection到内存
            self.collection.load()
            
            search_params = {
                "metric_type": "L2",
                "params": {"nprobe": 10}
            }
            
            results = self.collection.search(
                data=[query_vector],
                anns_field="vector",
                param=search_params,
                limit=top_k,
                output_fields=["registration_id", "dog_id"]
            )
            
            # 解析结果
            search_results = []
            for hits in results:
                for hit in hits:
                    search_results.append({
                        "id": hit.id,
                        "distance": hit.distance,
                        "similarity": 1 / (1 + hit.distance),  # 转换为相似度
                        "registration_id": hit.entity.get("registration_id"),
                        "dog_id": hit.entity.get("dog_id")
                    })
            
            return search_results
        except Exception as e:
            logger.error(f"向量搜索失败: {str(e)}")
            raise
