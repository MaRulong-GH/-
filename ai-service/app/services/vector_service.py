"""
向量数据库服务（支持双 Collection）

- dog_features_512: 整体 Re-ID 向量
- dog_nose_features: 鼻纹 Re-ID 向量
"""
from pymilvus import connections, Collection, utility, FieldSchema, CollectionSchema, DataType
from app.core.config import settings
import logging
from typing import List, Optional, Dict

logger = logging.getLogger(__name__)


class VectorService:
    """向量数据库服务（支持主集合 + 鼻纹集合）"""

    def __init__(self):
        self.collection = None          # 主集合（整体 Re-ID）
        self.nose_collection = None     # 鼻纹集合
        self._collection_name = None
        self._nose_collection_name = None
        self._connect()
        self._init_collection()
        if settings.NOSE_MODEL_ENABLED:
            self._init_nose_collection()

    def _connect(self):
        """连接 Milvus"""
        try:
            connections.connect(
                alias="default",
                host=settings.MILVUS_HOST,
                port=settings.MILVUS_PORT
            )
            logger.info(f"Milvus 连接成功: {settings.MILVUS_HOST}:{settings.MILVUS_PORT}")
        except Exception as e:
            logger.error(f"Milvus 连接失败: {str(e)}")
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

    # ==================== 主集合（整体 Re-ID） ====================

    def _init_collection(self):
        """初始化主集合"""
        try:
            base_name = settings.MILVUS_COLLECTION
            target_dim = settings.FEATURE_DIM
            name_512 = f"{base_name}_512" if target_dim == 512 else base_name

            if utility.has_collection(base_name):
                dim = self._get_collection_dim(base_name)
                if dim == target_dim:
                    self.collection = Collection(base_name)
                    self._collection_name = base_name
                    logger.info(f"主集合 '{base_name}' 已存在，维度: {target_dim}")
                elif target_dim == 512 and dim == 768:
                    logger.info(f"主集合 '{base_name}' 为 768 维，自动切换为 '{name_512}'")
                    self._ensure_collection(name_512, target_dim, is_nose=False)
                else:
                    raise ValueError(f"主集合维度不匹配: {dim} vs {target_dim}")
            else:
                create_name = name_512 if target_dim == 512 else base_name
                self._ensure_collection(create_name, target_dim, is_nose=False)
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"主集合初始化失败: {str(e)}")
            raise

    # ==================== 鼻纹集合 ====================

    def _init_nose_collection(self):
        """初始化鼻纹集合"""
        try:
            name = settings.NOSE_MILVUS_COLLECTION
            dim = settings.NOSE_FEATURE_DIM
            self._ensure_collection(name, dim, is_nose=True)
            logger.info(f"鼻纹集合就绪: '{self._nose_collection_name}', 维度: {dim}")
        except Exception as e:
            logger.warning(f"鼻纹集合初始化失败: {e}，鼻纹搜索不可用")

    def _ensure_collection(self, name: str, dim: int, is_nose: bool):
        """确保 collection 存在，不存在则创建"""
        if utility.has_collection(name):
            existing_dim = self._get_collection_dim(name)
            if existing_dim == dim:
                col = Collection(name)
                if is_nose:
                    self.nose_collection = col
                    self._nose_collection_name = name
                else:
                    self.collection = col
                    self._collection_name = name
                return
            raise ValueError(f"Collection '{name}' 维度 {existing_dim} != 期望 {dim}")

        self._create_collection(name, dim)
        col = Collection(name)
        if is_nose:
            self.nose_collection = col
            self._nose_collection_name = name
        else:
            self.collection = col
            self._collection_name = name
        logger.info(f"已创建 Collection '{name}'，维度: {dim}")

    def _create_collection(self, name: str, dim: int):
        """创建 Collection"""
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="registration_id", dtype=DataType.INT64),
            FieldSchema(name="dog_id", dtype=DataType.INT64),
        ]
        schema = CollectionSchema(fields=fields, description=f"犬只特征向量集合 ({name})")
        collection = Collection(name=name, schema=schema)
        index_params = {
            "metric_type": "L2",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024}
        }
        collection.create_index(field_name="vector", index_params=index_params)

    # ==================== 插入 ====================

    def insert(self, vectors: List[List[float]], registration_ids: List[int],
               dog_ids: List[int], collection_type: str = "body"):
        """
        插入向量

        collection_type: "body" → 主集合, "nose" → 鼻纹集合
        """
        col = self._get_collection(collection_type)
        expected_dim = settings.NOSE_FEATURE_DIM if collection_type == "nose" else settings.FEATURE_DIM

        if vectors and len(vectors[0]) != expected_dim:
            raise ValueError(
                f"向量维度错误: 收到 {len(vectors[0])} 维，期望 {expected_dim} 维 ({collection_type})"
            )

        try:
            entities = [vectors, registration_ids, dog_ids]
            col.insert(entities)
            col.flush()
            col_name = self._nose_collection_name if collection_type == "nose" else self._collection_name
            logger.info(f"成功插入 {len(vectors)} 条向量到 '{col_name}'")
        except Exception as e:
            logger.error(f"向量插入失败 ({collection_type}): {str(e)}")
            raise

    # ==================== 搜索 ====================

    def search(self, query_vector: List[float], top_k: int = 10,
               collection_type: str = "body") -> List[Dict]:
        """
        单路搜索

        collection_type: "body" | "nose"
        """
        col = self._get_collection(collection_type)
        expected_dim = settings.NOSE_FEATURE_DIM if collection_type == "nose" else settings.FEATURE_DIM

        if len(query_vector) != expected_dim:
            raise ValueError(
                f"查询向量维度错误: 收到 {len(query_vector)} 维，期望 {expected_dim} 维 ({collection_type})"
            )

        try:
            col.load()
            search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
            results = col.search(
                data=[query_vector],
                anns_field="vector",
                param=search_params,
                limit=top_k,
                output_fields=["registration_id", "dog_id"]
            )

            search_results = []
            for hits in results:
                for hit in hits:
                    # L2 距离 → 余弦相似度（模型输出已 L2 归一化）
                    # cos(θ) = 1 - L2² / 2，截断到 [0, 1]
                    cosine_sim = max(0.0, 1.0 - (hit.distance ** 2) / 2.0) if hit.distance < 2.0 else 0.0
                    search_results.append({
                        "id": hit.id,
                        "distance": hit.distance,
                        "similarity": cosine_sim,
                        "registration_id": hit.entity.get("registration_id"),
                        "dog_id": hit.entity.get("dog_id"),
                    })
            return search_results
        except Exception as e:
            logger.error(f"向量搜索失败 ({collection_type}): {str(e)}")
            raise

    def search_fused(self, body_vector: List[float],
                     nose_vector: Optional[List[float]] = None,
                     nose_quality: str = "none",
                     top_k: int = 10) -> Dict:
        """
        智能融合搜索（按每只狗的实际匹配情况动态调权）

        对每只狗分别判断:
          ① 鼻纹清晰 + 该狗在鼻纹库中匹配到 → 鼻纹 70% + 整体 30%
          ② 鼻纹模糊 + 该狗在鼻纹库中匹配到 → 鼻纹 30% + 整体 70%
          ③ 该狗只在整体库中匹配到（鼻纹库无） → 整体 100%（兜底）
          ④ 该狗只在鼻纹库中匹配到（整体库无） → 鼻纹 100%
        """
        # 全局鼻纹质量（决定有鼻纹匹配时的权重档位）
        if nose_quality == "clear":
            cfg_nose_w = settings.NOSE_WEIGHT_CLEAR    # 0.7
        elif nose_quality == "blurry":
            cfg_nose_w = settings.NOSE_WEIGHT_BLURRY   # 0.3
        else:
            cfg_nose_w = 0.0

        logger.info(f"融合搜索: nose_quality={nose_quality}, 配置鼻纹权重={cfg_nose_w:.0%}")

        # 1. 整体搜索（一定执行）
        body_results = self.search(body_vector, top_k=top_k, collection_type="body")

        # 2. 鼻纹搜索
        nose_results = []
        has_nose_search = False
        if cfg_nose_w > 0 and nose_vector is not None and self.nose_collection is not None:
            try:
                nose_results = self.search(nose_vector, top_k=top_k, collection_type="nose")
                has_nose_search = len(nose_results) > 0
            except Exception as e:
                logger.warning(f"鼻纹搜索失败，降级为整体 100%: {e}")

        if not has_nose_search:
            # 鼻纹完全不可用 → 整体 100%
            return {
                "results": body_results,
                "has_nose": False,
                "nose_quality": nose_quality,
                "nose_weight": 0.0,
                "body_weight": 1.0,
            }

        # 3. 按 dog_id 收集双路分数
        dog_scores: Dict[int, Dict] = {}

        # 标记哪些 dog_id 在鼻纹库中有匹配
        nose_dog_ids = set()

        # 整体匹配最低门槛
        BODY_MATCH_MIN = 0.1

        for r in body_results:
            if r["similarity"] < BODY_MATCH_MIN:
                continue
            dog_id = r["dog_id"]
            if dog_id not in dog_scores:
                dog_scores[dog_id] = {
                    "dog_id": dog_id,
                    "registration_id": r["registration_id"],
                    "body_similarity": r["similarity"],
                    "nose_similarity": 0.0,
                    "body_distance": r["distance"],
                    "has_body": True,
                    "has_nose": False,
                }
            elif r["similarity"] > dog_scores[dog_id]["body_similarity"]:
                dog_scores[dog_id]["body_similarity"] = r["similarity"]
                dog_scores[dog_id]["registration_id"] = r["registration_id"]
                dog_scores[dog_id]["body_distance"] = r["distance"]

        # 鼻纹匹配最低门槛：低于此值视为"未匹配到"，不参与融合
        NOSE_MATCH_MIN = 0.3

        for r in nose_results:
            dog_id = r["dog_id"]
            if r["similarity"] < NOSE_MATCH_MIN:
                continue  # 相似度太低，不算有效鼻纹匹配
            nose_dog_ids.add(dog_id)
            if dog_id not in dog_scores:
                dog_scores[dog_id] = {
                    "dog_id": dog_id,
                    "registration_id": r["registration_id"],
                    "body_similarity": 0.0,
                    "nose_similarity": r["similarity"],
                    "body_distance": r["distance"],
                    "has_body": False,
                    "has_nose": True,
                }
            else:
                dog_scores[dog_id]["has_nose"] = True
                if r["similarity"] > dog_scores[dog_id]["nose_similarity"]:
                    dog_scores[dog_id]["nose_similarity"] = r["similarity"]

        # 4. 打印融合前各路原始匹配率
        logger.info("=" * 60)
        logger.info("融合前各路原始匹配率:")
        logger.info(f"  整体搜索命中 {len(body_results)} 条, 鼻纹搜索命中 {len(nose_results)} 条")
        for dog_id, scores in sorted(dog_scores.items(),
                                     key=lambda x: max(x[1]["body_similarity"], x[1]["nose_similarity"]),
                                     reverse=True)[:10]:
            body_pct = scores["body_similarity"] * 100
            nose_pct = scores["nose_similarity"] * 100
            flags = []
            if scores["has_body"]:
                flags.append(f"整体={body_pct:.1f}%")
            if scores["has_nose"]:
                flags.append(f"鼻纹={nose_pct:.1f}%")
            logger.info(f"  dog_id={dog_id}: {', '.join(flags)}")
        logger.info("=" * 60)

        # 5. 按每只狗的实际匹配情况计算融合相似度
        fused_results = []
        for dog_id, scores in dog_scores.items():
            has_body = scores["has_body"]
            has_nose = scores["has_nose"]

            if has_body and has_nose:
                nw = cfg_nose_w
                bw = 1.0 - nw
                fused_sim = scores["nose_similarity"] * nw + scores["body_similarity"] * bw
            elif has_body and not has_nose:
                fused_sim = scores["body_similarity"]
                nw, bw = 0.0, 1.0
            elif has_nose and not has_body:
                fused_sim = scores["nose_similarity"]
                nw, bw = 1.0, 0.0
            else:
                continue

            logger.info(
                f"  dog_id={dog_id}: 整体={scores['body_similarity']*100:.1f}% 鼻纹={scores['nose_similarity']*100:.1f}% "
                f"→ 权重(nose={nw:.0%},body={bw:.0%}) → 融合={fused_sim*100:.1f}%"
            )

            fused_results.append({
                "dog_id": scores["dog_id"],
                "registration_id": scores["registration_id"],
                "similarity": fused_sim,
                "distance": scores["body_distance"],
                "nose_similarity": scores["nose_similarity"],
                "body_similarity": scores["body_similarity"],
                "actual_nose_weight": nw,
                "actual_body_weight": bw,
            })

        fused_results.sort(key=lambda x: x["similarity"], reverse=True)
        fused_results = fused_results[:top_k]

        return {
            "results": fused_results,
            "has_nose": True,
            "nose_quality": nose_quality,
            "nose_weight": cfg_nose_w,
            "body_weight": 1.0 - cfg_nose_w,
        }

    # ==================== 辅助 ====================

    def _get_collection(self, collection_type: str) -> Collection:
        """获取指定类型的 collection"""
        if collection_type == "nose":
            if self.nose_collection is None:
                raise RuntimeError("鼻纹集合未初始化，请检查 NOSE_MODEL_ENABLED 和 Milvus 配置")
            return self.nose_collection
        if self.collection is None:
            raise RuntimeError("主集合未初始化")
        return self.collection
