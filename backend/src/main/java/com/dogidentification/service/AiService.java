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
     * 提取图片特征（按 vectorType 选择模型）
     * vectorType: NOSE → 鼻纹模型, FRONT/SIDE → 主模型
     */
    List<Double> extractFeatures(MultipartFile file, String vectorType);

    /**
     * 融合搜索：上传图片 → 双路提取 → 双路搜索 → 加权融合
     * 返回 AI 服务的完整响应 data
     */
    Map<String, Object> searchFused(MultipartFile file, int topK);

    /**
     * 提取视频关键帧
     */
    List<String> extractKeyframes(MultipartFile file, int count);
    
    /**
     * 融合多帧特征
     */
    List<Double> fuseFeatures(List<List<Double>> featuresList, String method);
}

