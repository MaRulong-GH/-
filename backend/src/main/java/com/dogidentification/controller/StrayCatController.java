package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.entity.Cat;
import com.dogidentification.entity.CatRegistration;
import com.dogidentification.mapper.CatMapper;
import com.dogidentification.mapper.CatRegistrationMapper;
import com.dogidentification.service.FileUrlService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.Data;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Collectors;

@Tag(name = "流浪猫", description = "流浪猫公开查询（路人寻主自动登记 STRANGER）")
@RestController
@RequestMapping("/stray-cats")
@RequiredArgsConstructor
public class StrayCatController {

    private final CatMapper catMapper;
    private final CatRegistrationMapper catRegistrationMapper;
    private final FileUrlService fileUrlService;

    @Data
    public static class StrayCatItem {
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

    @Operation(summary = "流浪猫列表（分页）")
    @GetMapping("/page")
    public Result<Page<StrayCatItem>> listStrayCats(
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) Double latitude,
            @RequestParam(required = false) Double longitude
    ) {
        Page<Cat> catPage = new Page<>(page, size);
        LambdaQueryWrapper<Cat> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(Cat::getRegistrationType, "STRANGER");
        if (keyword != null && !keyword.isBlank()) {
            wrapper.and(w -> w.like(Cat::getName, keyword)
                    .or().like(Cat::getBreed, keyword)
                    .or().like(Cat::getAddress, keyword));
        }
        wrapper.orderByDesc(Cat::getCreatedAt);

        Page<Cat> result = catMapper.selectPage(catPage, wrapper);
        Page<StrayCatItem> respPage = new Page<>(result.getCurrent(), result.getSize(), result.getTotal());
        respPage.setRecords(toItems(result.getRecords(), latitude, longitude));
        return Result.success(respPage);
    }

    @Operation(summary = "附近的流浪猫（按距离排序）")
    @GetMapping("/nearby")
    public Result<List<StrayCatItem>> nearbyStrayCats(
            @RequestParam Double latitude,
            @RequestParam Double longitude,
            @RequestParam(defaultValue = "50") Double radiusKm,
            @RequestParam(defaultValue = "50") Integer limit
    ) {
        LambdaQueryWrapper<Cat> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(Cat::getRegistrationType, "STRANGER")
                .isNotNull(Cat::getLatitude)
                .isNotNull(Cat::getLongitude)
                .orderByDesc(Cat::getCreatedAt);

        List<Cat> all = catMapper.selectList(wrapper);

        List<StrayCatItem> items = toItems(all, latitude, longitude);
        items = items.stream()
                .filter(i -> i.getDistance() != null && i.getDistance() <= radiusKm)
                .sorted(Comparator.comparing(StrayCatItem::getDistance))
                .limit(limit)
                .collect(Collectors.toList());

        return Result.success(items);
    }

    private List<StrayCatItem> toItems(List<Cat> cats, Double userLat, Double userLng) {
        List<StrayCatItem> items = new ArrayList<>();
        for (Cat c : cats) {
            StrayCatItem item = new StrayCatItem();
            item.setId(c.getId());
            item.setName(c.getName());
            item.setBreed(c.getBreed());
            item.setColor(c.getColor());
            item.setGender(c.getGender());
            item.setDescription(c.getDescription());
            item.setLatitude(c.getLatitude());
            item.setLongitude(c.getLongitude());
            item.setAddress(c.getAddress());
            item.setStatus(c.getStatus());
            item.setCreatedAt(c.getCreatedAt());

            CatRegistration reg = catRegistrationMapper.selectLatestByCatId(c.getId());
            if (reg != null && reg.getFilePath() != null) {
                item.setImagePath(fileUrlService.getFileUrl(reg.getFilePath()));
            }

            if (userLat != null && userLng != null && c.getLatitude() != null && c.getLongitude() != null) {
                item.setDistance(haversine(userLat, userLng, c.getLatitude(), c.getLongitude()));
            }

            items.add(item);
        }
        return items;
    }

    private static double haversine(double lat1, double lon1, double lat2, double lon2) {
        final double R = 6371.0;
        double dLat = Math.toRadians(lat2 - lat1);
        double dLon = Math.toRadians(lon2 - lon1);
        double a = Math.sin(dLat / 2) * Math.sin(dLat / 2)
                + Math.cos(Math.toRadians(lat1)) * Math.cos(Math.toRadians(lat2))
                * Math.sin(dLon / 2) * Math.sin(dLon / 2);
        double dist = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
        return R * dist;
    }
}
