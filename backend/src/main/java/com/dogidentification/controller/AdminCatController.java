package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.dto.AdminCatResponse;
import com.dogidentification.entity.Cat;
import com.dogidentification.entity.CatRegistration;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.CatMapper;
import com.dogidentification.mapper.CatRegistrationMapper;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.FileUrlService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

@Tag(name = "猫只管理", description = "管理员后台猫只管理接口")
@RestController
@RequestMapping("/admin/cats")
@RequiredArgsConstructor
public class AdminCatController {

    private final CatMapper catMapper;
    private final UserMapper userMapper;
    private final CatRegistrationMapper catRegistrationMapper;
    private final FileUrlService fileUrlService;

    @Operation(summary = "分页查询猫只列表")
    @GetMapping
    public Result<Page<AdminCatResponse>> getCatList(
            @RequestParam(required = false) String name,
            @RequestParam(required = false) String ownerUsername,
            @RequestParam(required = false) String status,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size
    ) {
        Page<Cat> catPage = new Page<>(page, size);
        LambdaQueryWrapper<Cat> wrapper = new LambdaQueryWrapper<>();

        if (StringUtils.hasText(name)) {
            wrapper.like(Cat::getName, name);
        }
        if (StringUtils.hasText(status)) {
            wrapper.eq(Cat::getStatus, status);
        }
        if (StringUtils.hasText(ownerUsername)) {
            List<User> users = userMapper.selectList(new LambdaQueryWrapper<User>().like(User::getUsername, ownerUsername));
            if (users.isEmpty()) {
                Page<AdminCatResponse> empty = new Page<>(page, size, 0);
                empty.setRecords(List.of());
                return Result.success(empty);
            }
            Set<Long> userIds = users.stream().map(User::getId).collect(Collectors.toSet());
            wrapper.in(Cat::getUserId, userIds);
        }

        wrapper.orderByDesc(Cat::getCreatedAt);

        Page<Cat> pageResult = catMapper.selectPage(catPage, wrapper);
        if (pageResult.getRecords().isEmpty()) {
            Page<AdminCatResponse> empty = new Page<>(pageResult.getCurrent(), pageResult.getSize(), 0);
            empty.setRecords(List.of());
            return Result.success(empty);
        }

        Set<Long> ownerIds = pageResult.getRecords().stream().map(Cat::getUserId).filter(java.util.Objects::nonNull).collect(Collectors.toSet());
        Map<Long, User> ownerMap = userMapper.selectBatchIds(ownerIds).stream().collect(Collectors.toMap(User::getId, Function.identity()));

        Page<AdminCatResponse> respPage = new Page<>(pageResult.getCurrent(), pageResult.getSize(), pageResult.getTotal());
        List<AdminCatResponse> records = pageResult.getRecords().stream().map(cat -> {
            AdminCatResponse dto = new AdminCatResponse();
            dto.setId(cat.getId());
            dto.setName(cat.getName());
            dto.setBreed(cat.getBreed());
            dto.setColor(cat.getColor());
            dto.setGender(cat.getGender());
            dto.setBirthDate(cat.getBirthDate());
            dto.setDescription(cat.getDescription());
            dto.setLatitude(cat.getLatitude());
            dto.setLongitude(cat.getLongitude());
            dto.setAddress(cat.getAddress());
            dto.setStatus(cat.getStatus());
            dto.setRegistrationType(cat.getRegistrationType());
            dto.setCreatedAt(cat.getCreatedAt());
            dto.setUpdatedAt(cat.getUpdatedAt());

            User owner = ownerMap.get(cat.getUserId());
            if (owner != null) {
                dto.setOwnerId(owner.getId());
                dto.setOwnerUsername(owner.getUsername());
                dto.setOwnerPhone(owner.getPhone());
            }

            List<CatRegistration> allRegs = catRegistrationMapper.selectAllByCatId(cat.getId());
            if (!allRegs.isEmpty()) {
                List<String> paths = allRegs.stream()
                        .map(CatRegistration::getFilePath)
                        .filter(Objects::nonNull)
                        .map(fileUrlService::getFileUrl)
                        .collect(Collectors.toList());
                dto.setImagePaths(paths);
                dto.setImagePath(paths.get(paths.size() - 1));
            }
            return dto;
        }).collect(Collectors.toList());

        respPage.setRecords(records);
        return Result.success(respPage);
    }
}
