package com.dogidentification.service;

import org.springframework.web.multipart.MultipartFile;

import java.util.List;

public interface AiService {
    /**
     * 提取图片特征
     */
    List<Double> extractFeatures(MultipartFile file);
    
    /**
     * 提取视频关键帧
     */
    List<String> extractKeyframes(MultipartFile file, int count);
    
    /**
     * 融合多帧特征
     */
    List<Double> fuseFeatures(List<List<Double>> featuresList, String method);
}

