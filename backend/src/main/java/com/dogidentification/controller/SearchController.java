package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.dto.FindOwnerResult;
import com.dogidentification.entity.Dog;
import com.dogidentification.entity.Registration;
import com.dogidentification.entity.SearchRecord;
import com.dogidentification.entity.User;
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

import java.util.*;
import java.util.stream.Collectors;

/**
 * 寻找主人相关搜索接口
 */
@Tag(name = "寻找主人", description = "路人上传图片查找狗和主人")
@RestController
@RequestMapping("/search")
@RequiredArgsConstructor
@Slf4j
public class SearchController {

    private final AiService aiService;
    private final DogMapper dogMapper;
    private final RegistrationMapper registrationMapper;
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

            // 1. 调用 AI 服务提取特征  /features/extract
            List<Double> features = aiService.extractFeatures(file);
            if (features == null || features.isEmpty()) {
                return Result.error(500, "特征提取失败");
            }

            // 2. 调用 AI 服务 Milvus 搜索接口
            String url = aiServiceUrl + "/milvus/search";
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("query_vector", features);
            requestBody.put("top_k", 10);

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<Map<String, Object>> requestEntity = new HttpEntity<>(requestBody, headers);

            ResponseEntity<Map> response = restTemplate.exchange(
                    url,
                    HttpMethod.POST,
                    requestEntity,
                    Map.class
            );

            if (response.getStatusCode() != HttpStatus.OK || response.getBody() == null) {
                return Result.error(500, "向量搜索失败");
            }

            Map<String, Object> body = response.getBody();
            Map<String, Object> data = (Map<String, Object>) body.get("data");
            if (data == null) {
                return Result.error(500, "向量搜索结果为空");
            }

            List<Map<String, Object>> results =
                    (List<Map<String, Object>>) data.getOrDefault("results", Collections.emptyList());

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

            // 5. 组装返回结果
            List<FindOwnerResult> finalResults = new ArrayList<>();
            for (Map<String, Object> r : results) {
                Long regId = ((Number) r.get("registration_id")).longValue();
                Long dogId = ((Number) r.get("dog_id")).longValue();
                Double similarity = ((Number) r.get("similarity")).doubleValue();

                Registration registration = registrationMap.get(regId);
                Dog dog = dogMap.get(dogId);
                if (dog == null) {
                    continue;
                }
                User owner = dog.getUserId() != null ? userMap.get(dog.getUserId()) : null;

                FindOwnerResult item = new FindOwnerResult();
                item.setDogId(dog.getId());
                item.setDogName(dog.getName());
                item.setBreed(dog.getBreed());
                item.setColor(dog.getColor());
                item.setDogAddress(dog.getAddress());
                item.setStatus(dog.getStatus());
                if (registration != null) {
                    // 转换为完整URL
                    item.setDogImagePath(fileUrlService.getFileUrl(registration.getFilePath()));
                }
                item.setSimilarity(similarity);

                if (owner != null) {
                    item.setOwnerId(owner.getId());
                    item.setOwnerName(owner.getUsername());
                    item.setOwnerPhone(owner.getPhone());
                    item.setOwnerEmail(owner.getEmail());
                    item.setOwnerAddress(owner.getAddress());
                }

                finalResults.add(item);
            }

            // 6. 结果过滤与排序：相似度 > 0.5 的前 5 条
            finalResults = finalResults.stream()
                    .filter(result -> result.getSimilarity() > 0.5)
                    .sorted(Comparator.comparing(FindOwnerResult::getSimilarity).reversed())
                    .limit(5)
                    .collect(Collectors.toList());

            // 7. 保存搜索记录（异步）——包括未匹配的情况
            saveSearchRecord(file, finalResults, latitude, longitude, address);

            Map<String, Object> respData = new HashMap<>();
            respData.put("results", finalResults);
            respData.put("count", finalResults.size());

            String msg = finalResults.isEmpty() ? "未找到匹配的犬只" : "搜索成功";
            return Result.success(msg, respData);
        } catch (Exception e) {
            log.error("寻找主人搜索失败", e);
            saveFailedSearchRecord(file, latitude, longitude, address);
            return Result.error(500, "搜索失败: " + e.getMessage());
        }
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

