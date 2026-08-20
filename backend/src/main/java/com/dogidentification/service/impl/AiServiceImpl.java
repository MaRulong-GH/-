package com.dogidentification.service.impl;

import com.dogidentification.service.AiService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import java.util.*;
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
        return extractFeatures(file, "FRONT");
    }

    @Override
    public List<Double> extractCatFeatures(MultipartFile file, String vectorType) {
        try {
            String url = aiServiceUrl + "/features/cat/extract";

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);

            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("file", file.getResource());
            body.add("vector_type", vectorType != null ? vectorType : "FRONT");

            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

            ResponseEntity<Map> response = restTemplate.exchange(
                    url, HttpMethod.POST, requestEntity, Map.class
            );

            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                Map<String, Object> responseBody = response.getBody();
                Map<String, Object> data = (Map<String, Object>) responseBody.get("data");
                if (data != null && data.containsKey("features")) {
                    @SuppressWarnings("unchecked")
                    List<Double> features = (List<Double>) data.get("features");
                    if (features != null) {
                        log.info("猫特征提取成功，维度: {}, vectorType: {}", data.get("dim"), vectorType);
                        return features;
                    }
                }
            }
            throw new RuntimeException("猫特征提取失败");
        } catch (Exception e) {
            log.error("调用猫 AI 特征服务失败 (vectorType={})", vectorType, e);
            throw new RuntimeException("猫特征提取失败: " + e.getMessage());
        }
    }

    @Override
    public List<Double> extractFeatures(MultipartFile file, String vectorType) {
        try {
            String url = aiServiceUrl + "/features/extract";

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);

            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("file", file.getResource());
            body.add("vector_type", vectorType != null ? vectorType : "FRONT");

            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

            ResponseEntity<Map> response = restTemplate.exchange(
                    url, HttpMethod.POST, requestEntity, Map.class
            );

            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                Map<String, Object> responseBody = response.getBody();
                Map<String, Object> data = (Map<String, Object>) responseBody.get("data");
                if (data != null) {
                    List<Double> features = null;
                    if (data.containsKey("features")) {
                        features = (List<Double>) data.get("features");
                    } else if (data.containsKey("feature_sample")) {
                        features = (List<Double>) data.get("feature_sample");
                    }
                    if (features != null) {
                        log.info("特征提取成功，维度: {}, vectorType: {}", data.get("dim"), vectorType);
                        return features;
                    }
                }
            }
            throw new RuntimeException("特征提取失败");
        } catch (Exception e) {
            log.error("调用AI服务失败 (vectorType={})", vectorType, e);
            throw new RuntimeException("特征提取失败: " + e.getMessage());
        }
    }

    @Override
    public Map<String, Object> searchFusedCat(MultipartFile file, int topK) {
        try {
            String url = aiServiceUrl + "/features/cat/search-fused";

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);

            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("file", file.getResource());
            body.add("top_k", String.valueOf(topK));

            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

            ResponseEntity<Map> response = restTemplate.exchange(
                    url, HttpMethod.POST, requestEntity, Map.class
            );

            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                Map<String, Object> responseBody = response.getBody();
                Map<String, Object> data = (Map<String, Object>) responseBody.get("data");
                if (data != null) {
                    log.info("[cat] 融合搜索成功, has_nose={}, count={}",
                            data.get("has_nose"), data.get("count"));
                    return data;
                }
            }
            throw new RuntimeException("猫融合搜索失败");
        } catch (Exception e) {
            log.error("调用猫 AI 融合搜索失败", e);
            throw new RuntimeException("猫融合搜索失败: " + e.getMessage());
        }
    }

    @Override
    public Map<String, Object> searchFused(MultipartFile file, int topK) {
        try {
            String url = aiServiceUrl + "/features/search-fused";

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);

            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("file", file.getResource());
            body.add("top_k", String.valueOf(topK));

            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

            ResponseEntity<Map> response = restTemplate.exchange(
                    url, HttpMethod.POST, requestEntity, Map.class
            );

            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                Map<String, Object> responseBody = response.getBody();
                Map<String, Object> data = (Map<String, Object>) responseBody.get("data");
                if (data != null) {
                    log.info("融合搜索成功, has_nose={}, count={}",
                            data.get("has_nose"), data.get("count"));
                    return data;
                }
            }
            throw new RuntimeException("融合搜索失败");
        } catch (Exception e) {
            log.error("调用AI融合搜索失败", e);
            throw new RuntimeException("融合搜索失败: " + e.getMessage());
        }
    }

    @Override
    public Map<String, Object> deleteDogVectors(Long dogId) {
        return deletePetVectors("dog", dogId);
    }

    @Override
    public Map<String, Object> deleteCatVectors(Long catId) {
        return deletePetVectors("cat", catId);
    }

    @SuppressWarnings("unchecked")
    private Map<String, Object> deletePetVectors(String petType, Long petId) {
        if (petId == null || petId <= 0) {
            throw new IllegalArgumentException("宠物 ID 必须为正整数");
        }

        String url = aiServiceUrl + "/milvus/" + petType + "/" + petId;
        try {
            ResponseEntity<Map> response = restTemplate.exchange(
                    url,
                    HttpMethod.DELETE,
                    HttpEntity.EMPTY,
                    Map.class
            );
            Map<String, Object> body = response.getBody();
            if (response.getStatusCode().is2xxSuccessful()
                    && body != null
                    && Objects.equals(body.get("code"), 200)) {
                Object data = body.get("data");
                Map<String, Object> result = data instanceof Map
                        ? (Map<String, Object>) data
                        : Collections.emptyMap();
                log.info("AI 向量删除成功: type={}, id={}, result={}", petType, petId, result);
                return result;
            }
            throw new RuntimeException("AI 服务未返回成功结果");
        } catch (Exception e) {
            log.error("AI 向量删除失败: type={}, id={}", petType, petId, e);
            throw new RuntimeException("删除宠物向量失败: " + e.getMessage(), e);
        }
    }

    @Override
    public List<String> extractKeyframes(MultipartFile file, int count) {
        throw new UnsupportedOperationException("关键帧提取功能待实现");
    }

    @Override
    public List<Double> fuseFeatures(List<List<Double>> featuresList, String method) {
        throw new UnsupportedOperationException("特征融合功能待实现");
    }
}
