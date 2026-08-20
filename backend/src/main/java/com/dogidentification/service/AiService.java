package com.dogidentification.service;

import org.springframework.web.multipart.MultipartFile;

import java.util.List;
import java.util.Map;

public interface AiService {
    /**
     * 提取图片特征（默认使用主模型）
     */
    List<Double> extractFeatures(MultipartFile file);

    /**
     * 犬只图片特征（按 vectorType 选择模型）
     * vectorType: NOSE → 独立鼻纹模型（若启用），FRONT/SIDE → 主模型
     */
    List<Double> extractFeatures(MultipartFile file, String vectorType);

    /**
     * 猫只图片特征：仅一套猫主模型（AI 服务 {@code /features/cat/extract}）。
     * vectorType 仅影响预处理裁剪与 Milvus 写入集合（body / nose），并非第二套鼻纹权重。
     */
    List<Double> extractCatFeatures(MultipartFile file, String vectorType);

    /**
     * 融合搜索：上传图片 → 双路提取 → 双路搜索 → 加权融合
     * 返回 AI 服务的完整响应 data
     */
    Map<String, Object> searchFused(MultipartFile file, int topK);

    /**
     * 猫只融合搜索（与 {@link #searchFused} 对称，检索猫 Milvus）
     */
    Map<String, Object> searchFusedCat(MultipartFile file, int topK);

    /**
     * 从犬整体与鼻纹 Milvus 集合删除指定犬只的全部向量。
     */
    Map<String, Object> deleteDogVectors(Long dogId);

    /**
     * 从猫整体与局部 Milvus 集合删除指定猫只的全部向量。
     */
    Map<String, Object> deleteCatVectors(Long catId);

    /**
     * 提取视频关键帧
     */
    List<String> extractKeyframes(MultipartFile file, int count);
    
    /**
     * 融合多帧特征
     */
    List<Double> fuseFeatures(List<List<Double>> featuresList, String method);
}

