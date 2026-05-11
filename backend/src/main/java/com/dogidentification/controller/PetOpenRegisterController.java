package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.entity.Cat;
import com.dogidentification.entity.Dog;
import com.dogidentification.mapper.CatMapper;
import com.dogidentification.mapper.DogMapper;
import com.dogidentification.service.AiService;
import com.dogidentification.service.CatRegistrationService;
import com.dogidentification.service.RegistrationService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;

/**
 * 开放测试用：脚本批量注册宠物，无需登录。
 */
@Slf4j
@RestController
@RequestMapping
public class PetOpenRegisterController {

    private static final String DEFAULT_BREED = "未知";
    private static final String DEFAULT_COLOR = "未知";
    private static final String DEFAULT_GENDER = "UNKNOWN";
    private static final String DEFAULT_BIRTH_DATE = "2020-01-01";
    private static final String DEFAULT_DESCRIPTION = "开放测试接口脚本注册";
    private static final String DEFAULT_STATUS = "ACTIVE";
    /** 相似度低于该阈值则视为低置信度，返回空结果 */
    private static final double SIMILARITY_THRESHOLD = 0.30;
    private static final int TOP_K_MIN = 1;
    private static final int TOP_K_MAX = 50;

    private final RegistrationService registrationService;
    private final CatRegistrationService catRegistrationService;
    private final AiService aiService;
    private final DogMapper dogMapper;
    private final CatMapper catMapper;
    private final long systemUserId;

    public PetOpenRegisterController(
            RegistrationService registrationService,
            CatRegistrationService catRegistrationService,
            AiService aiService,
            DogMapper dogMapper,
            CatMapper catMapper,
            @Value("${app.open-pet-register.system-user-id:1}") long systemUserId
    ) {
        this.registrationService = registrationService;
        this.catRegistrationService = catRegistrationService;
        this.aiService = aiService;
        this.dogMapper = dogMapper;
        this.catMapper = catMapper;
        this.systemUserId = systemUserId;
    }

    @Operation(summary = "开放测试：脚本注册宠物（无需登录）", description = "multipart：pet_id、animal（dog/cat，不区分大小写）、images（可多图；每张均按 FRONT 注册）")
    @PostMapping("/pets/register")
    public ResponseEntity<Map<String, Object>> registerOpen(
            @RequestParam("pet_id") String petId,
            @RequestParam("animal") String animal,
            @RequestParam(value = "images", required = false) MultipartFile[] images
    ) {
        String name = petId == null ? "" : petId.trim();
        if (name.isEmpty()) {
            return fail(HttpStatus.BAD_REQUEST, "pet_id 不能为空");
        }

        String kind = normalizeAnimal(animal);
        if (kind == null) {
            return fail(HttpStatus.BAD_REQUEST, "animal 须为 dog 或 cat（不区分大小写，如 DOG、Cat）");
        }

        List<MultipartFile> files = filterAndSortImages(images);
        if (files.isEmpty()) {
            return fail(HttpStatus.BAD_REQUEST, "请至少上传一张图片（images）");
        }

        MultipartFile[] selectedFiles = files.toArray(MultipartFile[]::new);
        String[] vectorTypes = new String[selectedFiles.length];
        Arrays.fill(vectorTypes, "FRONT");

        Long uid = systemUserId;
        Result<?> result;
        if ("dog".equals(kind)) {
            result = registrationService.registerDogWithMultiImages(
                    name,
                    DEFAULT_BREED,
                    DEFAULT_COLOR,
                    DEFAULT_GENDER,
                    DEFAULT_BIRTH_DATE,
                    DEFAULT_DESCRIPTION,
                    DEFAULT_STATUS,
                    null,
                    null,
                    null,
                    selectedFiles,
                    vectorTypes,
                    uid
            );
        } else {
            result = catRegistrationService.registerCatWithMultiImages(
                    name,
                    DEFAULT_BREED,
                    DEFAULT_COLOR,
                    DEFAULT_GENDER,
                    DEFAULT_BIRTH_DATE,
                    DEFAULT_DESCRIPTION,
                    DEFAULT_STATUS,
                    null,
                    null,
                    null,
                    selectedFiles,
                    vectorTypes,
                    uid
            );
        }

        if (result.getCode() != null && result.getCode() == 200) {
            return ResponseEntity.ok(Map.of("success", true));
        }
        String msg = Optional.ofNullable(result.getMessage()).orElse("注册失败");
        log.warn("[open-pet-register] 失败 pet_id={} animal={} code={} msg={}", name, kind, result.getCode(), msg);
        HttpStatus status = result.getCode() != null && result.getCode() == 400 ? HttpStatus.BAD_REQUEST : HttpStatus.INTERNAL_SERVER_ERROR;
        return fail(status, msg);
    }

    @Operation(summary = "开放测试：按图搜索宠物（无需登录）", description = "multipart：image、animal（dog/cat，不区分大小写）、top_k（默认 10）")
    @PostMapping("/pets/search")
    public ResponseEntity<Map<String, Object>> searchOpen(
            @RequestParam("image") MultipartFile image,
            @RequestParam("animal") String animal,
            @RequestParam(value = "top_k", required = false, defaultValue = "10") int topK
    ) {
        if (image == null || image.isEmpty()) {
            return fail(HttpStatus.BAD_REQUEST, "image 不能为空");
        }
        String ct = image.getContentType();
        if (ct == null || !ct.startsWith("image/")) {
            return fail(HttpStatus.BAD_REQUEST, "请上传图片文件（image）");
        }

        String kind = normalizeAnimal(animal);
        if (kind == null) {
            return fail(HttpStatus.BAD_REQUEST, "animal 须为 dog 或 cat（不区分大小写，如 DOG、Cat）");
        }

        int k = topK;
        if (k < TOP_K_MIN) {
            k = TOP_K_MIN;
        }
        if (k > TOP_K_MAX) {
            k = TOP_K_MAX;
        }

        try {
            Map<String, Object> fused;
            if ("dog".equals(kind)) {
                fused = aiService.searchFused(image, k);
            } else {
                fused = aiService.searchFusedCat(image, k);
            }

            @SuppressWarnings("unchecked")
            List<Map<String, Object>> raw =
                    (List<Map<String, Object>>) fused.getOrDefault("results", Collections.emptyList());

            // 按宠物 ID 去重，保留最高相似度
            Map<Long, Double> bestByPetId = new LinkedHashMap<>();
            for (Map<String, Object> row : raw) {
                Double sim = toDouble(row.get("similarity"));
                if (sim == null) {
                    continue;
                }
                Long petId = extractPetId(row, kind);
                if (petId == null) {
                    continue;
                }
                bestByPetId.merge(petId, sim, Math::max);
            }

            double maxSim = bestByPetId.values().stream().mapToDouble(Double::doubleValue).max().orElse(0.0);
            if (bestByPetId.isEmpty() || maxSim < SIMILARITY_THRESHOLD) {
                Map<String, Object> data = new HashMap<>();
                data.put("results", Collections.emptyList());
                data.put("reason", "LOW_CONFIDENCE");
                return okData(data);
            }

            List<Map<String, Object>> ranked = new ArrayList<>();
            bestByPetId.entrySet().stream()
                    .filter(e -> e.getValue() >= SIMILARITY_THRESHOLD)
                    .sorted(Map.Entry.<Long, Double>comparingByValue().reversed())
                    .limit(k)
                    .forEach(e -> {
                        String petName = resolvePetName(e.getKey(), kind);
                        if (petName == null) {
                            return;
                        }
                        double s = round4(e.getValue());
                        Map<String, Object> item = new HashMap<>();
                        item.put("pet_id", petName);
                        item.put("score", s);
                        item.put("confidence", s);
                        ranked.add(item);
                    });

            for (int i = 0; i < ranked.size(); i++) {
                ranked.get(i).put("rank", i + 1);
            }

            if (ranked.isEmpty()) {
                Map<String, Object> dataEmpty = new HashMap<>();
                dataEmpty.put("results", Collections.emptyList());
                dataEmpty.put("reason", "LOW_CONFIDENCE");
                return okData(dataEmpty);
            }

            Map<String, Object> data = new HashMap<>();
            data.put("results", ranked);
            return okData(data);
        } catch (Exception e) {
            log.error("[open-pet-search] 搜索失败 animal={}", kind, e);
            return fail(HttpStatus.INTERNAL_SERVER_ERROR, "搜索失败: " + e.getMessage());
        }
    }

    private static Long extractPetId(Map<String, Object> row, String kind) {
        Object v = "dog".equals(kind) ? row.get("dog_id") : row.get("cat_id");
        if (v instanceof Number n) {
            return n.longValue();
        }
        return null;
    }

    private String resolvePetName(Long petEntityId, String kind) {
        if ("dog".equals(kind)) {
            Dog d = dogMapper.selectById(petEntityId);
            return d != null ? d.getName() : null;
        }
        Cat c = catMapper.selectById(petEntityId);
        return c != null ? c.getName() : null;
    }

    private static Double toDouble(Object o) {
        if (o instanceof Number n) {
            return n.doubleValue();
        }
        return null;
    }

    private static double round4(double v) {
        return Math.round(v * 10000.0) / 10000.0;
    }

    private static ResponseEntity<Map<String, Object>> okData(Map<String, Object> data) {
        Map<String, Object> body = new HashMap<>();
        body.put("success", true);
        body.put("data", data);
        return ResponseEntity.ok(body);
    }

    /**
     * 归一化开放接口的 animal 参数（dog / DOG / cat / CAT 等）。
     *
     * @return "dog"、"cat"，无法识别时返回 null
     */
    private static String normalizeAnimal(String animal) {
        if (animal == null) {
            return null;
        }
        String k = animal.trim().toLowerCase(Locale.ROOT);
        if (k.isEmpty()) {
            return null;
        }
        if ("dog".equals(k)) {
            return "dog";
        }
        if ("cat".equals(k)) {
            return "cat";
        }
        return null;
    }

    private static List<MultipartFile> filterAndSortImages(MultipartFile[] images) {
        if (images == null || images.length == 0) {
            return List.of();
        }
        List<MultipartFile> list = new ArrayList<>();
        for (MultipartFile f : images) {
            if (f != null && !f.isEmpty()) {
                list.add(f);
            }
        }
        list.sort(Comparator.comparing(
                f -> Optional.ofNullable(f.getOriginalFilename()).orElse(""),
                String.CASE_INSENSITIVE_ORDER
        ));
        return list;
    }

    private static ResponseEntity<Map<String, Object>> fail(HttpStatus status, String message) {
        Map<String, Object> body = new HashMap<>();
        body.put("success", false);
        body.put("message", message);
        return ResponseEntity.status(status).body(body);
    }
}
