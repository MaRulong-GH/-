package com.dogidentification.service.impl;

import com.dogidentification.common.Result;
import com.dogidentification.dto.DogRegistrationRequest;
import com.dogidentification.dto.RegistrationResponse;
import com.dogidentification.entity.Dog;
import com.dogidentification.entity.Registration;
import com.dogidentification.mapper.DogMapper;
import com.dogidentification.mapper.RegistrationMapper;
import com.dogidentification.service.AiService;
import com.dogidentification.service.MinioService;
import com.dogidentification.service.RegistrationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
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
public class RegistrationServiceImpl implements RegistrationService {

    private final DogMapper dogMapper;
    private final RegistrationMapper registrationMapper;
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
    public Result<RegistrationResponse> registerDog(DogRegistrationRequest request, Long userId) {
        long startTime = System.currentTimeMillis();
        
        try {
            MultipartFile file = request.getFile();
            if (file == null || file.isEmpty()) {
                return Result.error(400, "文件不能为空");
            }

            // 1. 保存文件
            String filePath = saveFile(file, userId);
            log.info("文件保存成功: {}", filePath);

            // 2. 创建犬只档案
            Dog dog = createDog(request, userId);
            dogMapper.insert(dog);
            log.info("犬只档案创建成功: dogId={}", dog.getId());

            // 3. 创建注册记录（状态：处理中）
            Registration registration = new Registration();
            registration.setDogId(dog.getId());
            registration.setRegistrationType("IMAGE");
            // 设置向量类型：FRONT(正面照), SIDE(侧面照), NOSE(鼻纹照)
            String vectorType = request.getVectorType();
            registration.setVectorType(vectorType != null ? vectorType : "FRONT");
            registration.setFilePath(filePath);
            // DB file_type 为 VARCHAR(20)，只存 MIME 子类型或截断
            registration.setFileType(truncateFileType(file.getContentType(), 20));
            registration.setFileSize(file.getSize());
            registration.setFrameCount(1);
            registration.setStatus("PROCESSING");
            registration.setFeatureDim(512);
//            registration.setFeatureDim(768); //默认使用768维度
            registration.setCreatedAt(LocalDateTime.now());
            registration.setUpdatedAt(LocalDateTime.now());
            registrationMapper.insert(registration);
            log.info("注册记录创建成功: registrationId={}, vectorType={}", registration.getId(), registration.getVectorType());

            // 4. 提取特征（按 vectorType 选择模型）
            String vt = registration.getVectorType();
            List<Double> features = aiService.extractFeatures(file, vt);
            log.info("特征提取成功，维度: {}, vectorType: {}", features.size(), vt);

            // 5. 保存向量到 Milvus（NOSE → 鼻纹集合，其他 → 主集合）
            String collectionType = "NOSE".equals(vt) ? "nose" : "body";
            String vectorId = saveVectorToMilvus(features, registration.getId(), dog.getId(), collectionType);
            registration.setVectorId(vectorId);
            registration.setStatus("SUCCESS");
            registration.setProcessingTime((int) (System.currentTimeMillis() - startTime));
            registration.setUpdatedAt(LocalDateTime.now());
            registrationMapper.updateById(registration);
            log.info("注册完成: registrationId={}, vectorId={}", registration.getId(), vectorId);

            // 6. 构建响应
            RegistrationResponse response = new RegistrationResponse();
            response.setRegistrationId(registration.getId());
            response.setDogId(dog.getId());
            response.setDogName(dog.getName());
            response.setRegistrationType(registration.getRegistrationType());
            response.setStatus(registration.getStatus());
            response.setVectorId(vectorId);
            response.setFeatureDim(registration.getFeatureDim());
            response.setProcessingTime(registration.getProcessingTime());
            response.setCreatedAt(registration.getCreatedAt());

            return Result.success("注册成功", response);
        } catch (Exception e) {
            log.error("注册失败", e);
            return Result.error(500, "注册失败: " + e.getMessage());
        }
    }

    @Override
    @Transactional
    public Result<RegistrationResponse> addImageToDog(Long dogId, DogRegistrationRequest request, Long userId) {
        long startTime = System.currentTimeMillis();
        try {
            Dog dog = dogMapper.selectById(dogId);
            if (dog == null) {
                return Result.error(404, "犬只不存在");
            }
            if (!dog.getUserId().equals(userId)) {
                return Result.error(403, "无权为该犬只添加图片");
            }

            MultipartFile file = request.getFile();
            if (file == null || file.isEmpty()) {
                return Result.error(400, "文件不能为空");
            }

            String filePath = saveFile(file, userId);

            Registration registration = new Registration();
            registration.setDogId(dogId);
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
            registrationMapper.insert(registration);

            String vt = registration.getVectorType();
            List<Double> features = aiService.extractFeatures(file, vt);
            String collectionType = "NOSE".equals(vt) ? "nose" : "body";
            String vectorId = saveVectorToMilvus(features, registration.getId(), dogId, collectionType);
            registration.setVectorId(vectorId);
            registration.setStatus("SUCCESS");
            registration.setProcessingTime((int) (System.currentTimeMillis() - startTime));
            registration.setUpdatedAt(LocalDateTime.now());
            registrationMapper.updateById(registration);
            log.info("追加图片完成: dogId={}, registrationId={}, vectorType={}, collection={}", dogId, registration.getId(), vt, collectionType);

            RegistrationResponse response = new RegistrationResponse();
            response.setRegistrationId(registration.getId());
            response.setDogId(dogId);
            response.setDogName(dog.getName());
            response.setRegistrationType(registration.getRegistrationType());
            response.setStatus(registration.getStatus());
            response.setVectorId(vectorId);
            response.setFeatureDim(registration.getFeatureDim());
            response.setProcessingTime(registration.getProcessingTime());
            response.setCreatedAt(registration.getCreatedAt());

            return Result.success("追加图片成功", response);
        } catch (Exception e) {
            log.error("追加图片失败", e);
            return Result.error(500, "追加图片失败: " + e.getMessage());
        }
    }

    @Override
    public Result<RegistrationResponse> registerDogWithVideo(DogRegistrationRequest request, Long userId) {
        // TODO: 实现视频注册
        return Result.error(501, "视频注册功能待实现");
    }

    @Override
    @Transactional
    public Result<RegistrationResponse> registerDogWithMultiImages(DogRegistrationRequest request, Long userId) {
        return Result.error(501, "请使用多图接口并传入 files 与 vectorTypes");
    }

    @Override
    @Transactional
    public Result<RegistrationResponse> registerDogWithMultiImages(String name, String breed, String color, String gender, String birthDate, String description, String status, Double latitude, Double longitude, String address, MultipartFile[] files, String[] vectorTypes, Long userId) {
        if (files == null || files.length == 0 || vectorTypes == null || vectorTypes.length != files.length) {
            return Result.error(400, "请上传至少一张照片，且每张照片需指定向量类型");
        }
        long startTime = System.currentTimeMillis();
        try {
            DogRegistrationRequest req = new DogRegistrationRequest();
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

            Dog dog = createDog(req, userId);
            dogMapper.insert(dog);
            log.info("犬只档案创建成功: dogId={}", dog.getId());

            RegistrationResponse lastResponse = null;
            for (int i = 0; i < files.length; i++) {
                MultipartFile file = files[i];
                if (file == null || file.isEmpty()) continue;
                String vt = i < vectorTypes.length ? vectorTypes[i] : "FRONT";
                if (vt == null || vt.isEmpty()) vt = "FRONT";

                String filePath = saveFile(file, userId);
                Registration registration = new Registration();
                registration.setDogId(dog.getId());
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
                registrationMapper.insert(registration);

                List<Double> features = aiService.extractFeatures(file, vt);
                String milvusCollectionType = "NOSE".equals(vt) ? "nose" : "body";
                String vectorId = saveVectorToMilvus(features, registration.getId(), dog.getId(), milvusCollectionType);
                registration.setVectorId(vectorId);
                registration.setStatus("SUCCESS");
                registration.setProcessingTime((int) (System.currentTimeMillis() - startTime));
                registration.setUpdatedAt(LocalDateTime.now());
                registrationMapper.updateById(registration);

                lastResponse = new RegistrationResponse();
                lastResponse.setRegistrationId(registration.getId());
                lastResponse.setDogId(dog.getId());
                lastResponse.setDogName(dog.getName());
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
            log.error("多图注册失败", e);
            return Result.error(500, "注册失败: " + e.getMessage());
        }
    }

    /**
     * 保存文件
     * 优先使用MinIO存储，若未启用则使用本地存储
     */
    private String saveFile(MultipartFile file, Long userId) throws IOException {
        // 优先使用MinIO
        if (minioService.isEnabled()) {
            String objectName = minioService.uploadFile(file, userId);
            log.info("文件已上传到MinIO: {}", objectName);
            return objectName;
        }
        
        // 回退到本地存储
        return saveFileToLocal(file, userId);
    }
    
    /**
     * 保存文件到本地（备用方案）
     */
    private String saveFileToLocal(MultipartFile file, Long userId) throws IOException {
        // 创建上传目录
        String dateDir = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy/MM/dd"));
        Path uploadDir = Paths.get(uploadPath, String.valueOf(userId), dateDir);
        Files.createDirectories(uploadDir);

        // 生成唯一文件名
        String originalFilename = file.getOriginalFilename();
        String extension = originalFilename != null && originalFilename.contains(".") 
            ? originalFilename.substring(originalFilename.lastIndexOf(".")) 
            : "";
        String filename = UUID.randomUUID().toString() + extension;

        // 保存文件
        Path filePath = uploadDir.resolve(filename);
        Files.write(filePath, file.getBytes());

        // 返回相对路径
        return Paths.get(String.valueOf(userId), dateDir, filename).toString().replace("\\", "/");
    }

    /**
     * 创建犬只档案
     */
    private Dog createDog(DogRegistrationRequest request, Long userId) {
        Dog dog = new Dog();
        dog.setUserId(userId);
        dog.setName(request.getName());
        dog.setBreed(request.getBreed());
        dog.setColor(request.getColor());
        dog.setGender(request.getGender() != null ? request.getGender() : "UNKNOWN");
        
        if (request.getBirthDate() != null && !request.getBirthDate().isEmpty()) {
            dog.setBirthDate(LocalDate.parse(request.getBirthDate()));
        }
        
        dog.setDescription(request.getDescription());
        dog.setLatitude(request.getLatitude());
        dog.setLongitude(request.getLongitude());
        dog.setAddress(request.getAddress());
        String status = request.getStatus();
        dog.setStatus(status != null && !status.isBlank() ? status : "ACTIVE");
        dog.setRegistrationType("USER");
        dog.setCreatedAt(LocalDateTime.now());
        dog.setUpdatedAt(LocalDateTime.now());
        
        return dog;
    }

    /**
     * 保存向量到 Milvus
     *
     * @param collectionType "body" → 主集合, "nose" → 鼻纹集合
     */
    private String saveVectorToMilvus(List<Double> features, Long registrationId, Long dogId, String collectionType) {
        try {
            String url = aiServiceUrl + "/milvus/insert";

            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("vectors", List.of(features));
            requestBody.put("registration_ids", List.of(registrationId.intValue()));
            requestBody.put("dog_ids", List.of(dogId.intValue()));
            requestBody.put("collection_type", collectionType);

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<Map<String, Object>> requestEntity = new HttpEntity<>(requestBody, headers);

            ResponseEntity<Map> response = restTemplate.exchange(
                    url, HttpMethod.POST, requestEntity, Map.class
            );

            if (response.getStatusCode() == HttpStatus.OK) {
                String vectorId = UUID.randomUUID().toString();
                log.info("向量保存到 Milvus 成功: vectorId={}, registrationId={}, dogId={}, collection={}",
                        vectorId, registrationId, dogId, collectionType);
                return vectorId;
            } else {
                throw new RuntimeException("Milvus 保存失败");
            }
        } catch (Exception e) {
            log.error("保存向量到 Milvus 失败 (collection={})", collectionType, e);
            String vectorId = UUID.randomUUID().toString();
            log.warn("使用临时 vectorId: {}", vectorId);
            return vectorId;
        }
    }

    /** DB file_type 列为 VARCHAR(20)，将 MIME 类型缩短：取子类型（如 image/jpeg -> jpeg）或截断至 maxLen。 */
    private static String truncateFileType(String contentType, int maxLen) {
        if (contentType == null || contentType.isEmpty()) return null;
        String part = contentType.contains("/") ? contentType.substring(contentType.lastIndexOf('/') + 1) : contentType;
        return part.length() <= maxLen ? part : part.substring(0, maxLen);
    }
}

