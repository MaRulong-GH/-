from pymilvus import connections, Collection, utility, FieldSchema, CollectionSchema, DataType
from app.core.config import settings
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)


class VectorService:
    """向量数据库服务"""
    
    def __init__(self):
        self.collection = None
        self._collection_name = None  # 实际使用的 collection 名称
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
    
    def _get_collection_dim(self, name: str) -> Optional[int]:
        """获取已存在 collection 的向量维度"""
        try:
            c = Collection(name)
            desc = c.describe()
            for f in desc.get("fields", []):
                if f.get("name") == "vector":
                    p = f.get("params")
                    return p.get("dim") if isinstance(p, dict) else None
            return None
        except Exception:
            return None

    def _init_collection(self):
        """初始化Collection。FEATURE_DIM=512 时若默认 collection 为 768 维，自动使用 dog_features_512。"""
        try:
            base_name = settings.MILVUS_COLLECTION
            target_dim = settings.FEATURE_DIM

            # 512 维时优先尝试带后缀的 collection（避免与旧 768 维混用）
            name_512 = f"{base_name}_512" if target_dim == 512 else base_name

            def try_use_or_create(name: str) -> bool:
                """使用已存在的 collection 或创建新的。成功返回 True。"""
                if utility.has_collection(name):
                    dim = self._get_collection_dim(name)
                    if dim == target_dim:
                        self.collection = Collection(name)
                        self._collection_name = name
                        logger.info(f"Collection '{name}' 已存在，向量维度: {target_dim}")
                        return True
                    if dim is not None:
                        return False  # 维度不对，换下一个
                # 不存在则创建
                self._create_collection(name)
                self.collection = Collection(name)
                self._collection_name = name
                logger.info(f"已创建 Collection '{name}'，向量维度: {target_dim}")
                return True

            # 先尝试配置的 collection 名
            if utility.has_collection(base_name):
                dim = self._get_collection_dim(base_name)
                if dim == target_dim:
                    self.collection = Collection(base_name)
                    self._collection_name = base_name
                    logger.info(f"Collection '{base_name}' 已存在，向量维度: {target_dim}")
                elif target_dim == 512 and dim == 768:
                    # 配置为 512 但当前是 768 维，自动使用 dog_features_512
                    logger.info(f"Collection '{base_name}' 为 768 维，当前使用 512 维模型，自动切换为 '{name_512}'")
                    if not try_use_or_create(name_512):
                        raise ValueError(
                            f"向量维度不匹配: '{base_name}' 为 768 维。"
                            f"请确保 FEATURE_DIM=512 时使用 512 维 Collection（已自动尝试 '{name_512}'）。"
                        )
                else:
                    raise ValueError(
                        f"向量维度不匹配: Collection '{base_name}' 为 {dim} 维，当前配置 FEATURE_DIM={target_dim}。"
                    )
            else:
                # 配置的 collection 不存在，创建（用带 _512 后缀或原名）
                create_name = name_512 if target_dim == 512 else base_name
                self._create_collection(create_name)
                self.collection = Collection(create_name)
                self._collection_name = create_name
                logger.info(f"已创建 Collection '{create_name}'，向量维度: {target_dim}")
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Collection初始化失败: {str(e)}")
            raise
    
    def _create_collection(self, name: str = None):
        """创建Collection"""
        name = name or settings.MILVUS_COLLECTION
        dim = settings.FEATURE_DIM
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="registration_id", dtype=DataType.INT64),
            FieldSchema(name="dog_id", dtype=DataType.INT64),
        ]
        schema = CollectionSchema(
            fields=fields,
            description="犬只特征向量集合"
        )
        collection = Collection(name=name, schema=schema)
        index_params = {
            "metric_type": "L2",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024}
        }
        collection.create_index(field_name="vector", index_params=index_params)
        logger.info(f"Collection '{name}' 创建成功，向量维度: {dim}")
    
    def insert(self, vectors: List[List[float]], registration_ids: List[int], dog_ids: List[int]):
        """插入向量"""
        if not self.collection:
            raise Exception("Collection未初始化")
        
        if vectors and len(vectors[0]) != settings.FEATURE_DIM:
            raise ValueError(
                f"向量维度错误: 收到 {len(vectors[0])} 维，期望 {settings.FEATURE_DIM} 维。"
                f"请确认 FEATURE_DIM 与特征提取模型一致。"
            )
        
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
        
        # 校验查询向量维度
        if len(query_vector) != settings.FEATURE_DIM:
            raise ValueError(
                f"查询向量维度错误: 收到 {len(query_vector)} 维，期望 {settings.FEATURE_DIM} 维。"
                f"请确认 FEATURE_DIM 与当前使用的模型一致（微调模型 512，预训练 ViT 768）。"
            )
        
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
