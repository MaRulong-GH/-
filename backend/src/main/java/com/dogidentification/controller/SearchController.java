package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.dto.FindOwnerGroupResult;
import com.dogidentification.dto.FindOwnerResult;
import com.dogidentification.entity.Cat;
import com.dogidentification.entity.CatRegistration;
import com.dogidentification.entity.Dog;
import com.dogidentification.entity.Registration;
import com.dogidentification.entity.SearchRecord;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.CatMapper;
import com.dogidentification.mapper.CatRegistrationMapper;
import com.dogidentification.mapper.DogMapper;
import com.dogidentification.mapper.RegistrationMapper;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.AiService;
import com.dogidentification.service.FileUrlService;
import com.dogidentification.service.MinioService;
import com.dogidentification.service.SearchRecordService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import java.time.LocalDateTime;
import java.util.*;
import java.util.concurrent.ThreadLocalRandom;
import java.util.stream.Collectors;

/**
 * 寻找主人相关搜索接口
 */
@Tag(name = "寻找主人", description = "路人上传图片查找犬/猫及主人")
@RestController
@RequestMapping("/search")
@RequiredArgsConstructor
@Slf4j
public class SearchController {

    private final AiService aiService;
    private final DogMapper dogMapper;
    private final CatMapper catMapper;
    private final RegistrationMapper registrationMapper;
    private final CatRegistrationMapper catRegistrationMapper;
    private final UserMapper userMapper;
    private final FileUrlService fileUrlService;
    private final MinioService minioService;
    private final SearchRecordService searchRecordService;

    @Value("${ai.service.url}")
    private String aiServiceUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    @Operation(summary = "上传狗狗图片搜索主人", description = "路人上传流浪狗照片，返回相似狗及主人信息")
    @PostMapping("/dog/image")
    public Result<?> searchDogByImage(
            @RequestParam("file") MultipartFile file,
            @RequestParam(value = "latitude", required = false) Double latitude,
            @RequestParam(value = "longitude", required = false) Double longitude,
            @RequestParam(value = "address", required = false) String address
    ) {
        try {
            if (file == null || file.isEmpty()) {
                return Result.error(400, "文件不能为空");
            }

            String contentType = file.getContentType();
            if (contentType == null || !contentType.startsWith("image/")) {
                return Result.error(400, "请上传图片文件");
            }

            // 1. 调用 AI 融合搜索（双路：鼻纹 60% + 整体 40%）
            Map<String, Object> fusedData = aiService.searchFused(file, 10);
            Boolean hasNose = (Boolean) fusedData.getOrDefault("has_nose", false);
            log.info("融合搜索完成, has_nose={}, nose_weight={}, body_weight={}",
                    hasNose, fusedData.get("nose_weight"), fusedData.get("body_weight"));

            List<Map<String, Object>> results =
                    (List<Map<String, Object>>) fusedData.getOrDefault("results", Collections.emptyList());

            // 同时也做单路提取（用于流浪宠物自动注册）
            List<Double> features = aiService.extractFeatures(file);

            // 3. 解析搜索结果，收集 registrationId 和 dogId
            List<Long> registrationIds = results.stream()
                    .map(r -> ((Number) r.get("registration_id")).longValue())
                    .toList();
            List<Long> dogIds = results.stream()
                    .map(r -> ((Number) r.get("dog_id")).longValue())
                    .toList();

            // 4. 批量查询注册记录、犬只和用户
            Map<Long, Registration> registrationMap = registrationIds.stream()
                    .distinct()
                    .map(registrationMapper::selectById)
                    .filter(Objects::nonNull)
                    .collect(Collectors.toMap(Registration::getId, r -> r));

            Map<Long, Dog> dogMap = dogIds.stream()
                    .distinct()
                    .map(dogMapper::selectById)
                    .filter(Objects::nonNull)
                    .collect(Collectors.toMap(Dog::getId, d -> d));

            // 收集所有主人 userId
            Set<Long> userIds = dogMap.values().stream()
                    .map(Dog::getUserId)
                    .filter(Objects::nonNull)
                    .collect(Collectors.toSet());

            Map<Long, User> userMap = new HashMap<>();
            for (Long userId : userIds) {
                User user = userMapper.selectById(userId);
                if (user != null) {
                    userMap.put(userId, user);
                }
            }

            // 5. 组装返回结果（同一 dogId 去重，保留最高相似度）
            Map<Long, FindOwnerResult> dogResultMap = new LinkedHashMap<>();
            for (Map<String, Object> r : results) {
                Long regId = ((Number) r.get("registration_id")).longValue();
                Long dogId = ((Number) r.get("dog_id")).longValue();
                Double similarity = ((Number) r.get("similarity")).doubleValue();

                Dog dog = dogMap.get(dogId);
                if (dog == null) {
                    continue;
                }

                FindOwnerResult existing = dogResultMap.get(dogId);
                if (existing != null) {
                    if (similarity > existing.getSimilarity()) {
                        existing.setSimilarity(similarity);
                        Registration registration = registrationMap.get(regId);
                        if (registration != null) {
                            existing.setDogImagePath(fileUrlService.getFileUrl(registration.getFilePath()));
                        }
                    }
                    continue;
                }

                Registration registration = registrationMap.get(regId);
                User owner = dog.getUserId() != null ? userMap.get(dog.getUserId()) : null;

                FindOwnerResult item = new FindOwnerResult();
                item.setDogId(dog.getId());
                item.setDogName(dog.getName());
                item.setBreed(dog.getBreed());
                item.setColor(dog.getColor());
                item.setDogAddress(dog.getAddress());
                item.setStatus(dog.getStatus());
                if (registration != null) {
                    item.setDogImagePath(fileUrlService.getFileUrl(registration.getFilePath()));
                }
                item.setSimilarity(similarity);

                // 查出该 dogId 下所有注册图片
                List<Registration> allRegs = registrationMapper.selectAllByDogId(dogId);
                List<String> allImagePaths = allRegs.stream()
                        .map(Registration::getFilePath)
                        .filter(Objects::nonNull)
                        .map(fileUrlService::getFileUrl)
                        .collect(Collectors.toList());
                item.setDogImagePaths(allImagePaths);

                if (owner != null) {
                    item.setOwnerId(owner.getId());
                    String nick = owner.getNickname();
                    if (nick != null && !nick.trim().isEmpty()) {
                        item.setOwnerName(nick.trim());
                    } else {
                        item.setOwnerName(owner.getUsername());
                    }
                    item.setOwnerPhone(owner.getPhone());
                    item.setOwnerEmail(owner.getEmail());
                    item.setOwnerAddress(owner.getAddress());
                }

                dogResultMap.put(dogId, item);
            }
            List<FindOwnerResult> finalResults = new ArrayList<>(dogResultMap.values());

            // 6. 判断最高相似度（基于原始结果，不过滤）
            double maxSimilarity = finalResults.stream()
                    .mapToDouble(FindOwnerResult::getSimilarity)
                    .max().orElse(0.0);

            // 7. 结果过滤与排序：相似度 > 0.5 的前 5 条
            finalResults = finalResults.stream()
                    .filter(result -> result.getSimilarity() > 0.5)
                    .sorted(Comparator.comparing(FindOwnerResult::getSimilarity).reversed())
                    .limit(5)
                    .collect(Collectors.toList());

            // 8. 按主人分组
            Map<Long, List<FindOwnerResult>> ownerGroups = new java.util.LinkedHashMap<>();
            for (FindOwnerResult r : finalResults) {
                Long key = r.getOwnerId() != null ? r.getOwnerId() : -r.getDogId();
                ownerGroups.computeIfAbsent(key, k -> new ArrayList<>()).add(r);
            }
            List<FindOwnerGroupResult> groupedResults = new ArrayList<>();
            for (Map.Entry<Long, List<FindOwnerResult>> entry : ownerGroups.entrySet()) {
                List<FindOwnerResult> items = entry.getValue();
                FindOwnerResult first = items.get(0);
                FindOwnerGroupResult group = new FindOwnerGroupResult();
                group.setOwnerId(first.getOwnerId());
                group.setOwnerName(first.getOwnerName());
                group.setOwnerPhone(first.getOwnerPhone());
                group.setOwnerEmail(first.getOwnerEmail());
                group.setOwnerAddress(first.getOwnerAddress());
                group.setMaxSimilarity(items.stream().mapToDouble(FindOwnerResult::getSimilarity).max().orElse(0));
                List<FindOwnerGroupResult.DogItem> dogItems = new ArrayList<>();
                for (FindOwnerResult fr : items) {
                    FindOwnerGroupResult.DogItem di = new FindOwnerGroupResult.DogItem();
                    di.setDogId(fr.getDogId());
                    di.setDogName(fr.getDogName());
                    di.setBreed(fr.getBreed());
                    di.setColor(fr.getColor());
                    di.setStatus(fr.getStatus());
                    di.setDogImagePath(fr.getDogImagePath());
                    di.setDogImagePaths(fr.getDogImagePaths());
                    di.setSimilarity(fr.getSimilarity());
                    di.setDogAddress(fr.getDogAddress());
                    dogItems.add(di);
                }
                group.setDogs(dogItems);
                groupedResults.add(group);
            }
            groupedResults.sort(Comparator.comparing(FindOwnerGroupResult::getMaxSimilarity).reversed());

            // 9. 保存搜索记录
            saveSearchRecord(file, finalResults, latitude, longitude, address);

            Map<String, Object> respData = new HashMap<>();
            respData.put("results", finalResults);
            respData.put("groupedResults", groupedResults);
            respData.put("count", finalResults.size());
            respData.put("hasNose", hasNose);
            respData.put("noseWeight", fusedData.get("nose_weight"));
            respData.put("bodyWeight", fusedData.get("body_weight"));
            respData.put("petKind", "dog");

            // 9. 无匹配或最高匹配度 < 50%，自动注册为流浪宠物
            if (maxSimilarity < 0.5) {
                Map<String, Object> strayInfo = autoRegisterStrayDog(file, features, latitude, longitude, address);
                respData.put("strayRegistered", true);
                respData.put("strayDog", strayInfo);
                return Result.success("未找到匹配的犬只，已自动登记为流浪宠物", respData);
            }

            String msg = finalResults.isEmpty() ? "未找到匹配的犬只" : "搜索成功";
            return Result.success(msg, respData);
        } catch (Exception e) {
            log.error("寻找主人搜索失败", e);
            saveFailedSearchRecord(file, latitude, longitude, address);
            return Result.error(500, "搜索失败: " + e.getMessage());
        }
    }

    @Operation(summary = "上传猫咪图片搜索主人", description = "路人上传走失猫照片，匹配已注册猫及主人；无高相似度时自动登记流浪猫")
    @PostMapping("/cat/image")
    public Result<?> searchCatByImage(
            @RequestParam("file") MultipartFile file,
            @RequestParam(value = "latitude", required = false) Double latitude,
            @RequestParam(value = "longitude", required = false) Double longitude,
            @RequestParam(value = "address", required = false) String address
    ) {
        try {
            if (file == null || file.isEmpty()) {
                return Result.error(400, "文件不能为空");
            }
            String contentType = file.getContentType();
            if (contentType == null || !contentType.startsWith("image/")) {
                return Result.error(400, "请上传图片文件");
            }

            Map<String, Object> fusedData = aiService.searchFusedCat(file, 10);
            Boolean hasNose = (Boolean) fusedData.getOrDefault("has_nose", false);
            log.info("[cat] 融合搜索完成, has_nose={}, nose_weight={}, body_weight={}",
                    hasNose, fusedData.get("nose_weight"), fusedData.get("body_weight"));

            @SuppressWarnings("unchecked")
            List<Map<String, Object>> results =
                    (List<Map<String, Object>>) fusedData.getOrDefault("results", Collections.emptyList());

            List<Double> features = aiService.extractCatFeatures(file, "FRONT");

            List<Long> registrationIds = results.stream()
                    .map(r -> ((Number) r.get("registration_id")).longValue())
                    .toList();
            List<Long> catIds = results.stream()
                    .map(r -> ((Number) r.get("cat_id")).longValue())
                    .toList();

            Map<Long, CatRegistration> registrationMap = registrationIds.stream()
                    .distinct()
                    .map(catRegistrationMapper::selectById)
                    .filter(Objects::nonNull)
                    .collect(Collectors.toMap(CatRegistration::getId, r -> r));

            Map<Long, Cat> catMap = catIds.stream()
                    .distinct()
                    .map(catMapper::selectById)
                    .filter(Objects::nonNull)
                    .collect(Collectors.toMap(Cat::getId, c -> c));

            Set<Long> userIds = catMap.values().stream()
                    .map(Cat::getUserId)
                    .filter(Objects::nonNull)
                    .collect(Collectors.toSet());

            Map<Long, User> userMap = new HashMap<>();
            for (Long userId : userIds) {
                User user = userMapper.selectById(userId);
                if (user != null) {
                    userMap.put(userId, user);
                }
            }

            Map<Long, FindOwnerResult> catResultMap = new LinkedHashMap<>();
            for (Map<String, Object> r : results) {
                Long regId = ((Number) r.get("registration_id")).longValue();
                Long catId = ((Number) r.get("cat_id")).longValue();
                Double similarity = ((Number) r.get("similarity")).doubleValue();

                Cat cat = catMap.get(catId);
                if (cat == null) {
                    continue;
                }

                FindOwnerResult existing = catResultMap.get(catId);
                if (existing != null) {
                    if (similarity > existing.getSimilarity()) {
                        existing.setSimilarity(similarity);
                        CatRegistration registration = registrationMap.get(regId);
                        if (registration != null) {
                            existing.setDogImagePath(fileUrlService.getFileUrl(registration.getFilePath()));
                        }
                    }
                    continue;
                }

                CatRegistration registration = registrationMap.get(regId);
                User owner = cat.getUserId() != null ? userMap.get(cat.getUserId()) : null;

                FindOwnerResult item = new FindOwnerResult();
                item.setDogId(cat.getId());
                item.setDogName(cat.getName());
                item.setBreed(cat.getBreed());
                item.setColor(cat.getColor());
                item.setStatus(cat.getStatus());
                item.setDogAddress(cat.getAddress());
                if (registration != null) {
                    item.setDogImagePath(fileUrlService.getFileUrl(registration.getFilePath()));
                }
                item.setSimilarity(similarity);

                List<CatRegistration> allRegs = catRegistrationMapper.selectAllByCatId(catId);
                List<String> allImagePaths = allRegs.stream()
                        .map(CatRegistration::getFilePath)
                        .filter(Objects::nonNull)
                        .map(fileUrlService::getFileUrl)
                        .collect(Collectors.toList());
                item.setDogImagePaths(allImagePaths);

                if (owner != null) {
                    item.setOwnerId(owner.getId());
                    String nick = owner.getNickname();
                    if (nick != null && !nick.trim().isEmpty()) {
                        item.setOwnerName(nick.trim());
                    } else {
                        item.setOwnerName(owner.getUsername());
                    }
                    item.setOwnerPhone(owner.getPhone());
                    item.setOwnerEmail(owner.getEmail());
                    item.setOwnerAddress(owner.getAddress());
                }

                catResultMap.put(catId, item);
            }
            List<FindOwnerResult> finalResults = new ArrayList<>(catResultMap.values());

            double maxSimilarity = finalResults.stream()
                    .mapToDouble(FindOwnerResult::getSimilarity)
                    .max().orElse(0.0);

            finalResults = finalResults.stream()
                    .filter(result -> result.getSimilarity() > 0.5)
                    .sorted(Comparator.comparing(FindOwnerResult::getSimilarity).reversed())
                    .limit(5)
                    .collect(Collectors.toList());

            Map<Long, List<FindOwnerResult>> ownerGroups = new java.util.LinkedHashMap<>();
            for (FindOwnerResult r : finalResults) {
                Long key = r.getOwnerId() != null ? r.getOwnerId() : -r.getDogId();
                ownerGroups.computeIfAbsent(key, k -> new ArrayList<>()).add(r);
            }
            List<FindOwnerGroupResult> groupedResults = new ArrayList<>();
            for (Map.Entry<Long, List<FindOwnerResult>> entry : ownerGroups.entrySet()) {
                List<FindOwnerResult> items = entry.getValue();
                FindOwnerResult first = items.get(0);
                FindOwnerGroupResult group = new FindOwnerGroupResult();
                group.setOwnerId(first.getOwnerId());
                group.setOwnerName(first.getOwnerName());
                group.setOwnerPhone(first.getOwnerPhone());
                group.setOwnerEmail(first.getOwnerEmail());
                group.setOwnerAddress(first.getOwnerAddress());
                group.setMaxSimilarity(items.stream().mapToDouble(FindOwnerResult::getSimilarity).max().orElse(0));
                List<FindOwnerGroupResult.DogItem> dogItems = new ArrayList<>();
                for (FindOwnerResult fr : items) {
                    FindOwnerGroupResult.DogItem di = new FindOwnerGroupResult.DogItem();
                    di.setDogId(fr.getDogId());
                    di.setDogName(fr.getDogName());
                    di.setBreed(fr.getBreed());
                    di.setColor(fr.getColor());
                    di.setStatus(fr.getStatus());
                    di.setDogImagePath(fr.getDogImagePath());
                    di.setDogImagePaths(fr.getDogImagePaths());
                    di.setSimilarity(fr.getSimilarity());
                    di.setDogAddress(fr.getDogAddress());
                    dogItems.add(di);
                }
                group.setDogs(dogItems);
                groupedResults.add(group);
            }
            groupedResults.sort(Comparator.comparing(FindOwnerGroupResult::getMaxSimilarity).reversed());

            saveSearchRecord(file, finalResults, latitude, longitude, address);

            Map<String, Object> respData = new HashMap<>();
            respData.put("results", finalResults);
            respData.put("groupedResults", groupedResults);
            respData.put("count", finalResults.size());
            respData.put("hasNose", hasNose);
            respData.put("noseWeight", fusedData.get("nose_weight"));
            respData.put("bodyWeight", fusedData.get("body_weight"));
            respData.put("petKind", "cat");

            // 最高相似度不足或未过线：与犬寻主一致，自动登记为流浪猫并写入猫 Milvus
            if (maxSimilarity < 0.5) {
                Map<String, Object> strayInfo = autoRegisterStrayCat(file, features, latitude, longitude, address);
                if (strayInfo.get("error") != null) {
                    respData.put("strayRegistered", false);
                    respData.put("strayRegisterError", String.valueOf(strayInfo.get("error")));
                    return Result.success("未找到匹配的猫咪，流浪猫自动登记失败", respData);
                }
                respData.put("strayRegistered", true);
                respData.put("strayDog", strayInfo);
                Map<String, Object> strayCat = new HashMap<>();
                strayCat.put("catId", strayInfo.get("catId"));
                strayCat.put("catName", strayInfo.get("catName"));
                strayCat.put("address", address);
                respData.put("strayCat", strayCat);
                return Result.success("未找到匹配的猫咪，已自动登记为流浪猫", respData);
            }

            String msg = finalResults.isEmpty() ? "未找到匹配的猫咪" : "搜索成功";
            return Result.success(msg, respData);
        } catch (Exception e) {
            log.error("[cat] 寻找主人搜索失败", e);
            saveFailedSearchRecord(file, latitude, longitude, address);
            return Result.error(500, "搜索失败: " + e.getMessage());
        }
    }

    /**
     * 自动注册流浪宠物：创建 Dog + Registration + 特征向量入库 Milvus
     */
    private Map<String, Object> autoRegisterStrayDog(MultipartFile file, List<Double> features,
                                                      Double latitude, Double longitude, String address) {
        try {
            String randomCode = generateRandomCode(6);
            String strayName = "流浪宠物" + randomCode;

            Dog dog = new Dog();
            dog.setName(strayName);
            dog.setBreed("未知");
            dog.setColor("未知");
            dog.setGender("UNKNOWN");
            dog.setDescription("路人拍照寻主时系统自动登记");
            dog.setLatitude(latitude);
            dog.setLongitude(longitude);
            dog.setAddress(address);
            dog.setStatus("STRAY");
            dog.setRegistrationType("STRANGER");
            dog.setCreatedAt(LocalDateTime.now());
            dog.setUpdatedAt(LocalDateTime.now());
            dogMapper.insert(dog);
            log.info("流浪宠物自动登记: dogId={}, name={}", dog.getId(), strayName);

            String filePath = minioService.isEnabled()
                    ? minioService.uploadFile(file, "stray/" + UUID.randomUUID() + getExtension(file))
                    : null;

            Registration registration = new Registration();
            registration.setDogId(dog.getId());
            registration.setRegistrationType("IMAGE");
            registration.setVectorType("FRONT");
            registration.setFilePath(filePath);
            registration.setFileType(file.getContentType());
            registration.setFileSize(file.getSize());
            registration.setFrameCount(1);
            registration.setStatus("PROCESSING");
            registration.setFeatureDim(features.size());
            registration.setCreatedAt(LocalDateTime.now());
            registration.setUpdatedAt(LocalDateTime.now());
            registrationMapper.insert(registration);

            String vectorId = saveVectorToMilvus(features, registration.getId(), dog.getId());
            registration.setVectorId(vectorId);
            registration.setStatus("SUCCESS");
            registration.setUpdatedAt(LocalDateTime.now());
            registrationMapper.updateById(registration);
            log.info("流浪宠物特征入库完成: registrationId={}, vectorId={}", registration.getId(), vectorId);

            Map<String, Object> info = new HashMap<>();
            info.put("dogId", dog.getId());
            info.put("dogName", strayName);
            info.put("address", address);
            return info;
        } catch (Exception e) {
            log.error("自动注册流浪宠物失败", e);
            Map<String, Object> info = new HashMap<>();
            info.put("error", "自动登记失败: " + e.getMessage());
            return info;
        }
    }

    /**
     * 流浪猫自动登记：Cat（无 userId）+ CatRegistration + 猫 Milvus body 集合
     */
    private Map<String, Object> autoRegisterStrayCat(MultipartFile file, List<Double> features,
                                                     Double latitude, Double longitude, String address) {
        try {
            String randomCode = generateRandomCode(6);
            String strayName = "流浪猫" + randomCode;

            Cat cat = new Cat();
            cat.setUserId(null);
            cat.setName(strayName);
            cat.setBreed("未知");
            cat.setColor("未知");
            cat.setGender("UNKNOWN");
            cat.setDescription("路人拍照寻主时系统自动登记（猫）");
            cat.setLatitude(latitude);
            cat.setLongitude(longitude);
            cat.setAddress(address);
            cat.setStatus("STRAY");
            cat.setRegistrationType("STRANGER");
            cat.setCreatedAt(LocalDateTime.now());
            cat.setUpdatedAt(LocalDateTime.now());
            catMapper.insert(cat);
            log.info("[cat] 流浪猫自动登记: catId={}, name={}", cat.getId(), strayName);

            String filePath = minioService.isEnabled()
                    ? minioService.uploadFile(file, "stray-cat/" + UUID.randomUUID() + getExtension(file))
                    : null;

            CatRegistration registration = new CatRegistration();
            registration.setCatId(cat.getId());
            registration.setRegistrationType("IMAGE");
            registration.setVectorType("FRONT");
            registration.setFilePath(filePath);
            registration.setFileType(truncateMimeForDb(file.getContentType()));
            registration.setFileSize(file.getSize());
            registration.setFrameCount(1);
            registration.setStatus("PROCESSING");
            registration.setFeatureDim(features.size());
            registration.setCreatedAt(LocalDateTime.now());
            registration.setUpdatedAt(LocalDateTime.now());
            catRegistrationMapper.insert(registration);

            String vectorId = saveVectorToMilvusStrayCat(features, registration.getId(), cat.getId());
            registration.setVectorId(vectorId);
            registration.setStatus("SUCCESS");
            registration.setUpdatedAt(LocalDateTime.now());
            catRegistrationMapper.updateById(registration);
            log.info("[cat] 流浪猫特征入库完成: registrationId={}, vectorId={}", registration.getId(), vectorId);

            Map<String, Object> info = new HashMap<>();
            info.put("catId", cat.getId());
            info.put("catName", strayName);
            info.put("dogId", cat.getId());
            info.put("dogName", strayName);
            info.put("address", address);
            return info;
        } catch (Exception e) {
            log.error("[cat] 自动注册流浪猫失败", e);
            Map<String, Object> info = new HashMap<>();
            info.put("error", "自动登记失败: " + e.getMessage());
            return info;
        }
    }

    private static String truncateMimeForDb(String contentType) {
        if (contentType == null || contentType.isEmpty()) return null;
        String part = contentType.contains("/") ? contentType.substring(contentType.lastIndexOf('/') + 1) : contentType;
        return part.length() <= 20 ? part : part.substring(0, 20);
    }

    private String saveVectorToMilvusStrayCat(List<Double> features, Long registrationId, Long catId) {
        try {
            String url = aiServiceUrl + "/milvus/cat/insert";
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("vectors", List.of(features));
            requestBody.put("registration_ids", List.of(registrationId.intValue()));
            requestBody.put("cat_ids", List.of(catId.intValue()));
            requestBody.put("collection_type", "body");

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<Map<String, Object>> requestEntity = new HttpEntity<>(requestBody, headers);

            ResponseEntity<Map> response = restTemplate.exchange(url, HttpMethod.POST, requestEntity, Map.class);
            if (response.getStatusCode() == HttpStatus.OK) {
                String vectorId = UUID.randomUUID().toString();
                log.info("[cat] 流浪猫向量保存到 Milvus 成功: vectorId={}", vectorId);
                return vectorId;
            }
        } catch (Exception e) {
            log.error("[cat] 流浪猫向量保存 Milvus 失败", e);
        }
        return UUID.randomUUID().toString();
    }

    private String saveVectorToMilvus(List<Double> features, Long registrationId, Long dogId) {
        try {
            String url = aiServiceUrl + "/milvus/insert";
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("vectors", List.of(features));
            requestBody.put("registration_ids", List.of(registrationId.intValue()));
            requestBody.put("dog_ids", List.of(dogId.intValue()));

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<Map<String, Object>> requestEntity = new HttpEntity<>(requestBody, headers);

            ResponseEntity<Map> response = restTemplate.exchange(url, HttpMethod.POST, requestEntity, Map.class);
            if (response.getStatusCode() == HttpStatus.OK) {
                String vectorId = UUID.randomUUID().toString();
                log.info("流浪宠物向量保存到Milvus成功: vectorId={}", vectorId);
                return vectorId;
            }
        } catch (Exception e) {
            log.error("流浪宠物向量保存Milvus失败", e);
        }
        return UUID.randomUUID().toString();
    }

    private static String generateRandomCode(int length) {
        String chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";
        StringBuilder sb = new StringBuilder(length);
        ThreadLocalRandom random = ThreadLocalRandom.current();
        for (int i = 0; i < length; i++) {
            sb.append(chars.charAt(random.nextInt(chars.length())));
        }
        return sb.toString();
    }

    private void saveSearchRecord(MultipartFile file, List<FindOwnerResult> results, Double latitude, Double longitude, String address) {
        try {
            SearchRecord record = new SearchRecord();

            String imagePath = minioService.isEnabled()
                    ? minioService.uploadFile(file, "search/" + UUID.randomUUID() + getExtension(file))
                    : null;
            record.setSearchImagePath(imagePath);
            record.setSearchType("IMAGE");
            record.setLatitude(latitude);
            record.setLongitude(longitude);
            record.setAddress(address);

            if (results.isEmpty()) {
                record.setResultCount(0);
                record.setStatus("NO_MATCH");
            } else {
                record.setResultCount(results.size());
                record.setStatus("SUCCESS");
                FindOwnerResult top = results.get(0);
                record.setTopSimilarity(top.getSimilarity());
                record.setMatchedDogId(top.getDogId());
                record.setMatchedDogName(top.getDogName());
                record.setMatchedDogImage(top.getDogImagePath());
                record.setMatchedOwnerName(top.getOwnerName());
            }

            searchRecordService.saveRecord(record);
        } catch (Exception e) {
            log.error("保存搜索记录失败", e);
        }
    }

    private void saveFailedSearchRecord(MultipartFile file, Double latitude, Double longitude, String address) {
        try {
            SearchRecord record = new SearchRecord();
            record.setSearchType("IMAGE");
            record.setStatus("FAILED");
            record.setResultCount(0);
            record.setLatitude(latitude);
            record.setLongitude(longitude);
            record.setAddress(address);
            searchRecordService.saveRecord(record);
        } catch (Exception e) {
            log.error("保存失败搜索记录失败", e);
        }
    }

    private String getExtension(MultipartFile file) {
        String originalFilename = file.getOriginalFilename();
        if (originalFilename != null && originalFilename.contains(".")) {
            return originalFilename.substring(originalFilename.lastIndexOf("."));
        }
        return ".jpg";
    }
}

