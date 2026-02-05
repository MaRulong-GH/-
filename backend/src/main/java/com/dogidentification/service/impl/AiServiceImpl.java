package com.dogidentification.service.impl;

import com.dogidentification.service.AiService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.FileSystemResource;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Slf4j
@Service
@RequiredArgsConstructor
public class AiServiceImpl implements AiService {

    @Value("${ai.service.url}")
    private String aiServiceUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    @Override
    public List<Double> extractFeatures(MultipartFile file) {
        try {
            String url = aiServiceUrl + "/features/extract";
            
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);
            
            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("file", file.getResource());
            
            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);
            
            ResponseEntity<Map> response = restTemplate.exchange(
                    url,
                    HttpMethod.POST,
                    requestEntity,
                    Map.class
            );
            
            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                Map<String, Object> responseBody = response.getBody();
                Map<String, Object> data = (Map<String, Object>) responseBody.get("data");
                if (data != null) {
                    // 优先使用完整特征向量
                    List<Double> features = null;
                    if (data.containsKey("features")) {
                        features = (List<Double>) data.get("features");
                    } else if (data.containsKey("feature_sample")) {
                        features = (List<Double>) data.get("feature_sample");
                    }
                    
                    if (features != null) {
                        log.info("特征提取成功，维度: {}", data.get("dim"));
                        return features;
                    }
                }
            }
            
            throw new RuntimeException("特征提取失败");
        } catch (Exception e) {
            log.error("调用AI服务失败", e);
            throw new RuntimeException("特征提取失败: " + e.getMessage());
        }
    }

    @Override
    public List<String> extractKeyframes(MultipartFile file, int count) {
        // TODO: 实现关键帧提取
        throw new UnsupportedOperationException("关键帧提取功能待实现");
    }

    @Override
    public List<Double> fuseFeatures(List<List<Double>> featuresList, String method) {
        // TODO: 实现特征融合
        throw new UnsupportedOperationException("特征融合功能待实现");
    }
}

