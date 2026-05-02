package com.dogidentification.service.impl;

import com.dogidentification.common.Result;
import com.dogidentification.dto.CatRegistrationRequest;
import com.dogidentification.dto.CatRegistrationResponse;
import com.dogidentification.entity.Cat;
import com.dogidentification.entity.CatRegistration;
import com.dogidentification.mapper.CatMapper;
import com.dogidentification.mapper.CatRegistrationMapper;
import com.dogidentification.service.AiService;
import com.dogidentification.service.CatRegistrationService;
import com.dogidentification.service.MinioService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Slf4j
@Service
@RequiredArgsConstructor
public class CatRegistrationServiceImpl implements CatRegistrationService {

    private final CatMapper catMapper;
    private final CatRegistrationMapper catRegistrationMapper;
    private final AiService aiService;
    private final MinioService minioService;
    private final RestTemplate restTemplate = new RestTemplate();

    @Value("${file.upload.path:/data/uploads}")
    private String uploadPath;

    @Value("${ai.service.url:http://localhost:8000/ai/v1}")
    private String aiServiceUrl;

    @Value("${file.upload.max-size:104857600}")
    private Long maxFileSize;

    @Override
    @Transactional
    public Result<CatRegistrationResponse> registerCat(CatRegistrationRequest request, Long userId) {
        long startTime = System.currentTimeMillis();
        try {
            MultipartFile file = request.getFile();
            if (file == null || file.isEmpty()) {
                return Result.error(400, "文件不能为空");
            }

            String filePath = saveFile(file, userId);
            log.info("[cat] 文件保存成功: {}", filePath);

            Cat cat = createCat(request, userId);
            catMapper.insert(cat);
            log.info("[cat] 档案创建成功: catId={}", cat.getId());

            CatRegistration registration = new CatRegistration();
            registration.setCatId(cat.getId());
            registration.setRegistrationType("IMAGE");
            String vectorType = request.getVectorType();
            registration.setVectorType(vectorType != null ? vectorType : "FRONT");
            registration.setFilePath(filePath);
            registration.setFileType(truncateFileType(file.getContentType(), 20));
            registration.setFileSize(file.getSize());
            registration.setFrameCount(1);
            registration.setStatus("PROCESSING");
            registration.setFeatureDim(512);
            registration.setCreatedAt(LocalDateTime.now());
            registration.setUpdatedAt(LocalDateTime.now());
            catRegistrationMapper.insert(registration);
            log.info("[cat] 注册记录创建: registrationId={}, vectorType={}", registration.getId(), registration.getVectorType());

            String vt = registration.getVectorType();
            List<Double> features = aiService.extractCatFeatures(file, vt);
            log.info("[cat] 特征提取成功，维度: {}, vectorType: {}", features.size(), vt);

            // 猫无独立鼻纹模型；nose/body 仅为 Milvus 分集合，特征均来自同一猫主模型
            String collectionType = "NOSE".equals(vt) ? "nose" : "body";
            String vectorId = saveVectorToMilvusForCat(features, registration.getId(), cat.getId(), collectionType);
            registration.setVectorId(vectorId);
            registration.setStatus("SUCCESS");
            registration.setProcessingTime((int) (System.currentTimeMillis() - startTime));
            registration.setUpdatedAt(LocalDateTime.now());
            catRegistrationMapper.updateById(registration);

            CatRegistrationResponse response = new CatRegistrationResponse();
            response.setRegistrationId(registration.getId());
            response.setCatId(cat.getId());
            response.setCatName(cat.getName());
            response.setRegistrationType(registration.getRegistrationType());
            response.setStatus(registration.getStatus());
            response.setVectorId(vectorId);
            response.setFeatureDim(registration.getFeatureDim());
            response.setProcessingTime(registration.getProcessingTime());
            response.setCreatedAt(registration.getCreatedAt());

            return Result.success("注册成功", response);
        } catch (Exception e) {
            log.error("[cat] 注册失败", e);
            return Result.error(500, "注册失败: " + e.getMessage());
        }
    }

    @Override
    @Transactional
    public Result<CatRegistrationResponse> addImageToCat(Long catId, CatRegistrationRequest request, Long userId) {
        long startTime = System.currentTimeMillis();
        try {
            Cat cat = catMapper.selectById(catId);
            if (cat == null) {
                return Result.error(404, "猫只不存在");
            }
            if (!cat.getUserId().equals(userId)) {
                return Result.error(403, "无权为该猫只添加图片");
            }

            MultipartFile file = request.getFile();
            if (file == null || file.isEmpty()) {
                return Result.error(400, "文件不能为空");
            }

            String filePath = saveFile(file, userId);

            CatRegistration registration = new CatRegistration();
            registration.setCatId(catId);
            registration.setRegistrationType("IMAGE");
            String vectorType = request.getVectorType();
            registration.setVectorType(vectorType != null ? vectorType : "FRONT");
            registration.setFilePath(filePath);
            registration.setFileType(truncateFileType(file.getContentType(), 20));
            registration.setFileSize(file.getSize());
            registration.setFrameCount(1);
            registration.setStatus("PROCESSING");
            registration.setFeatureDim(512);
            registration.setCreatedAt(LocalDateTime.now());
            registration.setUpdatedAt(LocalDateTime.now());
            catRegistrationMapper.insert(registration);

            String vt = registration.getVectorType();
            List<Double> features = aiService.extractCatFeatures(file, vt);
            // 猫无独立鼻纹模型；nose/body 仅为 Milvus 分集合
            String collectionType = "NOSE".equals(vt) ? "nose" : "body";
            String vectorId = saveVectorToMilvusForCat(features, registration.getId(), catId, collectionType);
            registration.setVectorId(vectorId);
            registration.setStatus("SUCCESS");
            registration.setProcessingTime((int) (System.currentTimeMillis() - startTime));
            registration.setUpdatedAt(LocalDateTime.now());
            catRegistrationMapper.updateById(registration);

            CatRegistrationResponse response = new CatRegistrationResponse();
            response.setRegistrationId(registration.getId());
            response.setCatId(catId);
            response.setCatName(cat.getName());
            response.setRegistrationType(registration.getRegistrationType());
            response.setStatus(registration.getStatus());
            response.setVectorId(vectorId);
            response.setFeatureDim(registration.getFeatureDim());
            response.setProcessingTime(registration.getProcessingTime());
            response.setCreatedAt(registration.getCreatedAt());

            return Result.success("追加图片成功", response);
        } catch (Exception e) {
            log.error("[cat] 追加图片失败", e);
            return Result.error(500, "追加图片失败: " + e.getMessage());
        }
    }

    @Override
    public Result<CatRegistrationResponse> registerCatWithVideo(CatRegistrationRequest request, Long userId) {
        return Result.error(501, "猫只视频注册功能待实现");
    }

    @Override
    public Result<CatRegistrationResponse> registerCatWithMultiImages(CatRegistrationRequest request, Long userId) {
        return Result.error(501, "请使用多图接口并传入 files 与 vectorTypes");
    }

    @Override
    @Transactional
    public Result<CatRegistrationResponse> registerCatWithMultiImages(
            String name,
            String breed,
            String color,
            String gender,
            String birthDate,
            String description,
            String status,
            Double latitude,
            Double longitude,
            String address,
            MultipartFile[] files,
            String[] vectorTypes,
            Long userId
    ) {
        if (files == null || files.length == 0 || vectorTypes == null || vectorTypes.length != files.length) {
            return Result.error(400, "请上传至少一张照片，且每张照片需指定向量类型");
        }
        long startTime = System.currentTimeMillis();
        try {
            CatRegistrationRequest req = new CatRegistrationRequest();
            req.setName(name);
            req.setBreed(breed);
            req.setColor(color);
            req.setGender(gender != null ? gender : "UNKNOWN");
            req.setBirthDate(birthDate);
            req.setDescription(description);
            req.setStatus(status);
            req.setLatitude(latitude);
            req.setLongitude(longitude);
            req.setAddress(address);

            Cat cat = createCat(req, userId);
            catMapper.insert(cat);
            log.info("[cat] 档案创建成功: catId={}", cat.getId());

            CatRegistrationResponse lastResponse = null;
            for (int i = 0; i < files.length; i++) {
                MultipartFile file = files[i];
                if (file == null || file.isEmpty()) continue;
                String vt = i < vectorTypes.length ? vectorTypes[i] : "FRONT";
                if (vt == null || vt.isEmpty()) vt = "FRONT";

                String filePath = saveFile(file, userId);
                CatRegistration registration = new CatRegistration();
                registration.setCatId(cat.getId());
                registration.setRegistrationType("IMAGE");
                registration.setVectorType(vt);
                registration.setFilePath(filePath);
                registration.setFileType(truncateFileType(file.getContentType(), 20));
                registration.setFileSize(file.getSize());
                registration.setFrameCount(1);
                registration.setStatus("PROCESSING");
                registration.setFeatureDim(512);
                registration.setCreatedAt(LocalDateTime.now());
                registration.setUpdatedAt(LocalDateTime.now());
                catRegistrationMapper.insert(registration);

                List<Double> features = aiService.extractCatFeatures(file, vt);
                // 猫无独立鼻纹模型；nose/body 仅为 Milvus 分集合
                String milvusCollectionType = "NOSE".equals(vt) ? "nose" : "body";
                String vectorId = saveVectorToMilvusForCat(features, registration.getId(), cat.getId(), milvusCollectionType);
                registration.setVectorId(vectorId);
                registration.setStatus("SUCCESS");
                registration.setProcessingTime((int) (System.currentTimeMillis() - startTime));
                registration.setUpdatedAt(LocalDateTime.now());
                catRegistrationMapper.updateById(registration);

                lastResponse = new CatRegistrationResponse();
                lastResponse.setRegistrationId(registration.getId());
                lastResponse.setCatId(cat.getId());
                lastResponse.setCatName(cat.getName());
                lastResponse.setRegistrationType(registration.getRegistrationType());
                lastResponse.setStatus(registration.getStatus());
                lastResponse.setVectorId(vectorId);
                lastResponse.setFeatureDim(registration.getFeatureDim());
                lastResponse.setProcessingTime(registration.getProcessingTime());
                lastResponse.setCreatedAt(registration.getCreatedAt());
            }

            if (lastResponse == null) {
                return Result.error(400, "未上传有效图片");
            }
            return Result.success("注册成功", lastResponse);
        } catch (Exception e) {
            log.error("[cat] 多图注册失败", e);
            return Result.error(500, "注册失败: " + e.getMessage());
        }
    }

    private String saveFile(MultipartFile file, Long userId) throws IOException {
        if (minioService.isEnabled()) {
            String objectName = minioService.uploadFile(file, userId);
            log.info("[cat] 文件已上传到MinIO: {}", objectName);
            return objectName;
        }
        return saveFileToLocal(file, userId);
    }

    private String saveFileToLocal(MultipartFile file, Long userId) throws IOException {
        String dateDir = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy/MM/dd"));
        Path uploadDir = Paths.get(uploadPath, String.valueOf(userId), dateDir);
        Files.createDirectories(uploadDir);

        String originalFilename = file.getOriginalFilename();
        String extension = originalFilename != null && originalFilename.contains(".")
                ? originalFilename.substring(originalFilename.lastIndexOf("."))
                : "";
        String filename = UUID.randomUUID().toString() + extension;

        Path filePath = uploadDir.resolve(filename);
        Files.write(filePath, file.getBytes());

        return Paths.get(String.valueOf(userId), dateDir, filename).toString().replace("\\", "/");
    }

    private Cat createCat(CatRegistrationRequest request, Long userId) {
        Cat cat = new Cat();
        cat.setUserId(userId);
        cat.setName(request.getName());
        cat.setBreed(request.getBreed());
        cat.setColor(request.getColor());
        cat.setGender(request.getGender() != null ? request.getGender() : "UNKNOWN");

        if (request.getBirthDate() != null && !request.getBirthDate().isEmpty()) {
            cat.setBirthDate(LocalDate.parse(request.getBirthDate()));
        }

        cat.setDescription(request.getDescription());
        cat.setLatitude(request.getLatitude());
        cat.setLongitude(request.getLongitude());
        cat.setAddress(request.getAddress());
        String st = request.getStatus();
        cat.setStatus(st != null && !st.isBlank() ? st : "ACTIVE");
        cat.setRegistrationType("USER");
        cat.setCreatedAt(LocalDateTime.now());
        cat.setUpdatedAt(LocalDateTime.now());
        return cat;
    }

    /**
     * 写入猫只专用 Milvus 集合（与 /milvus/insert 解耦）
     */
    private String saveVectorToMilvusForCat(List<Double> features, Long registrationId, Long catId, String collectionType) {
        try {
            String url = aiServiceUrl + "/milvus/cat/insert";

            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("vectors", List.of(features));
            requestBody.put("registration_ids", List.of(registrationId.intValue()));
            requestBody.put("cat_ids", List.of(catId.intValue()));
            requestBody.put("collection_type", collectionType);

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<Map<String, Object>> requestEntity = new HttpEntity<>(requestBody, headers);

            ResponseEntity<Map> response = restTemplate.exchange(
                    url, HttpMethod.POST, requestEntity, Map.class
            );

            if (response.getStatusCode() == HttpStatus.OK) {
                String vectorId = UUID.randomUUID().toString();
                log.info("[cat] Milvus 写入成功: vectorId={}, registrationId={}, catId={}, collection={}",
                        vectorId, registrationId, catId, collectionType);
                return vectorId;
            }
            throw new RuntimeException("Milvus 保存失败");
        } catch (Exception e) {
            log.error("[cat] Milvus 保存失败 (collection={})", collectionType, e);
            String vectorId = UUID.randomUUID().toString();
            log.warn("[cat] 使用临时 vectorId: {}", vectorId);
            return vectorId;
        }
    }

    private static String truncateFileType(String contentType, int maxLen) {
        if (contentType == null || contentType.isEmpty()) return null;
        String part = contentType.contains("/") ? contentType.substring(contentType.lastIndexOf('/') + 1) : contentType;
        return part.length() <= maxLen ? part : part.substring(0, maxLen);
    }
}
