package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.entity.Dog;
import com.dogidentification.entity.Registration;
import com.dogidentification.mapper.DogMapper;
import com.dogidentification.mapper.RegistrationMapper;
import com.dogidentification.service.FileUrlService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.Data;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

@Tag(name = "流浪宠物", description = "流浪宠物公开查询接口")
@RestController
@RequestMapping("/stray-dogs")
@RequiredArgsConstructor
public class StrayDogController {

    private final DogMapper dogMapper;
    private final RegistrationMapper registrationMapper;
    private final FileUrlService fileUrlService;

    @Data
    public static class StrayDogItem {
        private Long id;
        private String name;
        private String breed;
        private String color;
        private String gender;
        private String description;
        private Double latitude;
        private Double longitude;
        private String address;
        private String status;
        private String imagePath;
        private LocalDateTime createdAt;
        private Double distance;
    }

    @Operation(summary = "流浪宠物列表（分页）")
    @GetMapping("/page")
    public Result<Page<StrayDogItem>> listStrayDogs(
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) Double latitude,
            @RequestParam(required = false) Double longitude
    ) {
        Page<Dog> dogPage = new Page<>(page, size);
        LambdaQueryWrapper<Dog> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(Dog::getRegistrationType, "STRANGER");
        if (keyword != null && !keyword.isBlank()) {
            wrapper.and(w -> w.like(Dog::getName, keyword)
                    .or().like(Dog::getBreed, keyword)
                    .or().like(Dog::getAddress, keyword));
        }
        wrapper.orderByDesc(Dog::getCreatedAt);

        Page<Dog> result = dogMapper.selectPage(dogPage, wrapper);
        Page<StrayDogItem> respPage = new Page<>(result.getCurrent(), result.getSize(), result.getTotal());
        respPage.setRecords(toItems(result.getRecords(), latitude, longitude));
        return Result.success(respPage);
    }

    @Operation(summary = "附近的流浪宠物（按距离排序）")
    @GetMapping("/nearby")
    public Result<List<StrayDogItem>> nearbyStrayDogs(
            @RequestParam Double latitude,
            @RequestParam Double longitude,
            @RequestParam(defaultValue = "50") Double radiusKm,
            @RequestParam(defaultValue = "50") Integer limit
    ) {
        LambdaQueryWrapper<Dog> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(Dog::getRegistrationType, "STRANGER")
                .isNotNull(Dog::getLatitude)
                .isNotNull(Dog::getLongitude)
                .orderByDesc(Dog::getCreatedAt);

        List<Dog> all = dogMapper.selectList(wrapper);

        List<StrayDogItem> items = toItems(all, latitude, longitude);
        items = items.stream()
                .filter(i -> i.getDistance() != null && i.getDistance() <= radiusKm)
                .sorted(Comparator.comparing(StrayDogItem::getDistance))
                .limit(limit)
                .collect(Collectors.toList());

        return Result.success(items);
    }

    private List<StrayDogItem> toItems(List<Dog> dogs, Double userLat, Double userLng) {
        List<StrayDogItem> items = new ArrayList<>();
        for (Dog d : dogs) {
            StrayDogItem item = new StrayDogItem();
            item.setId(d.getId());
            item.setName(d.getName());
            item.setBreed(d.getBreed());
            item.setColor(d.getColor());
            item.setGender(d.getGender());
            item.setDescription(d.getDescription());
            item.setLatitude(d.getLatitude());
            item.setLongitude(d.getLongitude());
            item.setAddress(d.getAddress());
            item.setStatus(d.getStatus());
            item.setCreatedAt(d.getCreatedAt());

            Registration reg = registrationMapper.selectLatestByDogId(d.getId());
            if (reg != null) {
                item.setImagePath(fileUrlService.getFileUrl(reg.getFilePath()));
            }

            if (userLat != null && userLng != null && d.getLatitude() != null && d.getLongitude() != null) {
                item.setDistance(haversine(userLat, userLng, d.getLatitude(), d.getLongitude()));
            }

            items.add(item);
        }
        return items;
    }

    /**
     * Haversine 公式计算两点间球面距离（单位：千米）
     */
    private static double haversine(double lat1, double lon1, double lat2, double lon2) {
        final double R = 6371.0;
        double dLat = Math.toRadians(lat2 - lat1);
        double dLon = Math.toRadians(lon2 - lon1);
        double a = Math.sin(dLat / 2) * Math.sin(dLat / 2)
                + Math.cos(Math.toRadians(lat1)) * Math.cos(Math.toRadians(lat2))
                * Math.sin(dLon / 2) * Math.sin(dLon / 2);
        double c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
        return R * c;
    }
}
