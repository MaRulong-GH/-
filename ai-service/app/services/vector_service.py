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


def _cat_hits_preview(hits: List[Dict], label: str, top: int = 5) -> str:
    """融合前 Milvus 检索摘要（仅 cat_id 与相似度，避免刷屏）"""
    if not hits:
        return f"{label}: 0条"
    parts = [f"{h.get('cat_id')}:{float(h.get('similarity', 0)):.4f}" for h in hits[:top]]
    suffix = f" …共{len(hits)}条" if len(hits) > top else f" 共{len(hits)}条"
    return f"{label}: " + ",".join(parts) + suffix


def _cat_fused_preview(rows: List[Dict], top: int = 5) -> str:
    """融合后结果摘要：融合相似度 + 分路相似度 + 实际权重"""
    if not rows:
        return "融合后: 0条"
    chunks = []
    for h in rows[:top]:
        chunks.append(
            f"cat={h.get('cat_id')} sim={float(h.get('similarity', 0)):.4f} "
            f"(body={float(h.get('body_similarity', 0)):.4f},nose={float(h.get('nose_similarity', 0)):.4f},"
            f"w_n={float(h.get('actual_nose_weight', 0)):.2f}/w_b={float(h.get('actual_body_weight', 0)):.2f})"
        )
    suffix = f" …共{len(rows)}条" if len(rows) > top else f" 共{len(rows)}条"
    return "融合后 top: " + " | ".join(chunks) + suffix


class VectorService:
    """向量数据库服务（支持主集合 + 鼻纹集合）"""

    def __init__(self):
        self.collection = None          # 主集合（整体 Re-ID）
        self.nose_collection = None     # 鼻纹集合
        self._collection_name = None
        self._nose_collection_name = None
        # 猫只独立集合（schema 使用 cat_id）
        self.cat_collection = None
        self.cat_nose_collection = None
        self._cat_collection_name = None
        self._cat_nose_collection_name = None
        self._connect()
        self._init_collection()
        if settings.NOSE_MODEL_ENABLED:
            self._init_nose_collection()
        try:
            self._init_cat_collections()
        except Exception as e:
            logger.warning(f"猫 Milvus 集合初始化跳过或失败（猫注册将降级）: {e}")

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

    # ==================== 猫只集合（与犬只解耦） ====================

    def _create_cat_vector_collection(self, name: str, dim: int):
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="registration_id", dtype=DataType.INT64),
            FieldSchema(name="cat_id", dtype=DataType.INT64),
        ]
        schema = CollectionSchema(fields=fields, description=f"猫只特征向量 ({name})")
        collection = Collection(name=name, schema=schema)
        index_params = {
            "metric_type": "L2",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024},
        }
        collection.create_index(field_name="vector", index_params=index_params)

    def _init_cat_collections(self):
        body_name = getattr(settings, "MILVUS_CAT_COLLECTION", "cat_features")
        dim = settings.FEATURE_DIM
        if utility.has_collection(body_name):
            existing_dim = self._get_collection_dim(body_name)
            if existing_dim != dim:
                raise ValueError(f"猫主集合 '{body_name}' 维度 {existing_dim} != 期望 {dim}")
            self.cat_collection = Collection(body_name)
            self._cat_collection_name = body_name
        else:
            self._create_cat_vector_collection(body_name, dim)
            self.cat_collection = Collection(body_name)
            self._cat_collection_name = body_name
        logger.info(f"猫主集合就绪: '{self._cat_collection_name}', 维度: {dim}")

        # 猫无独立鼻纹小模型；以下 nose 集合存主模型在「面部裁剪」下的向量，开关复用 NOSE_MODEL_ENABLED 仅为部署兼容
        if settings.NOSE_MODEL_ENABLED:
            nose_name = getattr(settings, "MILVUS_CAT_NOSE_COLLECTION", "cat_nose_features")
            ndim = settings.NOSE_FEATURE_DIM
            if utility.has_collection(nose_name):
                ed = self._get_collection_dim(nose_name)
                if ed != ndim:
                    raise ValueError(f"猫鼻纹集合 '{nose_name}' 维度 {ed} != 期望 {ndim}")
                self.cat_nose_collection = Collection(nose_name)
                self._cat_nose_collection_name = nose_name
            else:
                self._create_cat_vector_collection(nose_name, ndim)
                self.cat_nose_collection = Collection(nose_name)
                self._cat_nose_collection_name = nose_name
            logger.info(f"猫鼻纹集合就绪: '{self._cat_nose_collection_name}', 维度: {ndim}")

    def _get_cat_collection(self, collection_type: str) -> Collection:
        if collection_type == "nose":
            if self.cat_nose_collection is None:
                raise RuntimeError("猫鼻纹集合未初始化")
            return self.cat_nose_collection
        if self.cat_collection is None:
            raise RuntimeError("猫主向量集合未初始化")
        return self.cat_collection

    def insert_cat(
        self,
        vectors: List[List[float]],
        registration_ids: List[int],
        cat_ids: List[int],
        collection_type: str = "body",
    ):
        """插入猫只向量（独立 collection，字段 cat_id）"""
        col = self._get_cat_collection(collection_type)
        expected_dim = settings.NOSE_FEATURE_DIM if collection_type == "nose" else settings.FEATURE_DIM
        if vectors and len(vectors[0]) != expected_dim:
            raise ValueError(
                f"猫向量维度错误: 收到 {len(vectors[0])} 维，期望 {expected_dim} 维 ({collection_type})"
            )
        entities = [vectors, registration_ids, cat_ids]
        col.insert(entities)
        col.flush()
        cname = self._cat_nose_collection_name if collection_type == "nose" else self._cat_collection_name
        logger.info(f"成功插入 {len(vectors)} 条猫向量到 '{cname}'")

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

    # ==================== 猫只向量搜索（独立 collection，字段 cat_id）====================

    def search_cat(
        self,
        query_vector: List[float],
        top_k: int = 10,
        collection_type: str = "body",
    ) -> List[Dict]:
        """在猫 Milvus 集合中检索（body / nose）"""
        col = self._get_cat_collection(collection_type)
        expected_dim = settings.NOSE_FEATURE_DIM if collection_type == "nose" else settings.FEATURE_DIM

        if len(query_vector) != expected_dim:
            raise ValueError(
                f"猫查询向量维度错误: 收到 {len(query_vector)} 维，期望 {expected_dim} 维 ({collection_type})"
            )

        try:
            col.load()
            search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
            results = col.search(
                data=[query_vector],
                anns_field="vector",
                param=search_params,
                limit=top_k,
                output_fields=["registration_id", "cat_id"],
            )

            search_results = []
            for hits in results:
                for hit in hits:
                    cosine_sim = max(0.0, 1.0 - (hit.distance ** 2) / 2.0) if hit.distance < 2.0 else 0.0
                    search_results.append({
                        "id": hit.id,
                        "distance": hit.distance,
                        "similarity": cosine_sim,
                        "registration_id": hit.entity.get("registration_id"),
                        "cat_id": hit.entity.get("cat_id"),
                    })
            return search_results
        except Exception as e:
            logger.error(f"猫向量搜索失败 ({collection_type}): {str(e)}")
            raise

    def search_fused_cat(
        self,
        body_vector: List[float],
        nose_vector: Optional[List[float]] = None,
        nose_quality: str = "none",
        top_k: int = 10,
    ) -> Dict:
        """猫只融合检索（逻辑与犬 search_fused 对称，使用 cat_id 与猫 Milvus 集合）"""
        if nose_quality == "clear":
            cfg_nose_w = settings.NOSE_WEIGHT_CLEAR
        elif nose_quality == "blurry":
            cfg_nose_w = settings.NOSE_WEIGHT_BLURRY
        else:
            cfg_nose_w = 0.0

        logger.info(
            f"[cat] 融合搜索: nose_quality={nose_quality}, "
            f"分路权重 nose集合={cfg_nose_w:.0%} body集合={1.0 - cfg_nose_w:.0%} "
            f"(同一猫主模型，仅 Milvus 分集合；配置项 NOSE_WEIGHT_CLEAR/BLURRY)"
        )

        body_results = self.search_cat(body_vector, top_k=top_k, collection_type="body")
        logger.info(f"[cat] 融合前 {_cat_hits_preview(body_results, 'body集合')}")

        nose_results = []
        has_nose_search = False
        if cfg_nose_w > 0 and nose_vector is not None and self.cat_nose_collection is not None:
            try:
                nose_results = self.search_cat(nose_vector, top_k=top_k, collection_type="nose")
                has_nose_search = len(nose_results) > 0
                logger.info(f"[cat] 融合前 {_cat_hits_preview(nose_results, 'nose集合')}")
            except Exception as e:
                logger.warning(f"[cat] nose 集合检索失败，降级为仅 body 集合: {e}")

        if not has_nose_search:
            out = []
            for r in body_results:
                out.append({
                    "cat_id": r["cat_id"],
                    "registration_id": r["registration_id"],
                    "similarity": r["similarity"],
                    "distance": r["distance"],
                    "nose_similarity": 0.0,
                    "body_similarity": r["similarity"],
                    "actual_nose_weight": 0.0,
                    "actual_body_weight": 1.0,
                })
            logger.info(f"[cat] 未走 nose 分路或未命中，输出等同 body 排序；{_cat_fused_preview(out[:top_k])}")
            return {
                "results": out[:top_k],
                "has_nose": False,
                "nose_quality": nose_quality,
                "nose_weight": 0.0,
                "body_weight": 1.0,
            }

        cat_scores: Dict[int, Dict] = {}
        BODY_MATCH_MIN = 0.1
        NOSE_MATCH_MIN = 0.3

        for r in body_results:
            if r["similarity"] < BODY_MATCH_MIN:
                continue
            cid = r["cat_id"]
            if cid not in cat_scores:
                cat_scores[cid] = {
                    "cat_id": cid,
                    "registration_id": r["registration_id"],
                    "body_similarity": r["similarity"],
                    "nose_similarity": 0.0,
                    "body_distance": r["distance"],
                    "has_body": True,
                    "has_nose": False,
                }
            elif r["similarity"] > cat_scores[cid]["body_similarity"]:
                cat_scores[cid]["body_similarity"] = r["similarity"]
                cat_scores[cid]["registration_id"] = r["registration_id"]
                cat_scores[cid]["body_distance"] = r["distance"]

        for r in nose_results:
            cid = r["cat_id"]
            if r["similarity"] < NOSE_MATCH_MIN:
                continue
            if cid not in cat_scores:
                cat_scores[cid] = {
                    "cat_id": cid,
                    "registration_id": r["registration_id"],
                    "body_similarity": 0.0,
                    "nose_similarity": r["similarity"],
                    "body_distance": r["distance"],
                    "has_body": False,
                    "has_nose": True,
                }
            else:
                cat_scores[cid]["has_nose"] = True
                if r["similarity"] > cat_scores[cid]["nose_similarity"]:
                    cat_scores[cid]["nose_similarity"] = r["similarity"]

        fused_results = []
        for cid, scores in cat_scores.items():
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

            fused_results.append({
                "cat_id": scores["cat_id"],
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

        logger.info(f"[cat] {_cat_fused_preview(fused_results)}")

        return {
            "results": fused_results,
            "has_nose": True,
            "nose_quality": nose_quality,
            "nose_weight": cfg_nose_w,
            "body_weight": 1.0 - cfg_nose_w,
        }

    # ==================== 删除 ====================

    def delete_dog_vectors(self, dog_id: int) -> Dict:
        """从犬整体与鼻纹集合中物理删除指定犬只的全部向量。"""
        return self._delete_pet_vectors(
            pet_id=dog_id,
            id_field="dog_id",
            collections=[self.collection, self.nose_collection],
            pet_label="dog",
        )

    def delete_cat_vectors(self, cat_id: int) -> Dict:
        """从猫整体与局部集合中物理删除指定猫只的全部向量。"""
        return self._delete_pet_vectors(
            pet_id=cat_id,
            id_field="cat_id",
            collections=[self.cat_collection, self.cat_nose_collection],
            pet_label="cat",
        )

    def _delete_pet_vectors(
        self,
        pet_id: int,
        id_field: str,
        collections: List[Optional[Collection]],
        pet_label: str,
    ) -> Dict:
        if pet_id <= 0:
            raise ValueError("宠物 ID 必须为正整数")

        details = []
        total_deleted = 0
        expr = f"{id_field} == {int(pet_id)}"

        for collection in collections:
            if collection is None:
                continue
            result = collection.delete(expr=expr)
            collection.flush()
            deleted_count = int(getattr(result, "delete_count", 0) or 0)
            total_deleted += deleted_count
            details.append({
                "collection": collection.name,
                "deleted_count": deleted_count,
            })

        logger.info(
            "Milvus 宠物向量删除完成: type=%s, id=%s, deleted=%s, collections=%s",
            pet_label,
            pet_id,
            total_deleted,
            [item["collection"] for item in details],
        )
        return {
            "pet_type": pet_label,
            "pet_id": pet_id,
            "deleted_count": total_deleted,
            "collections": details,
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
