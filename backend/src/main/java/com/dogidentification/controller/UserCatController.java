package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.dto.CatUpdateRequest;
import com.dogidentification.dto.MyCatResponse;
import com.dogidentification.entity.Cat;
import com.dogidentification.entity.CatRegistration;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.CatMapper;
import com.dogidentification.mapper.CatRegistrationMapper;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.FileUrlService;
import com.dogidentification.service.PetDeletionService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.stream.Collectors;

@Tag(name = "用户-我的猫只", description = "用户猫只列表与管理（与犬只接口独立）")
@RestController
@RequestMapping("/user/cats")
@RequiredArgsConstructor
public class UserCatController {

    private final CatMapper catMapper;
    private final CatRegistrationMapper catRegistrationMapper;
    private final UserMapper userMapper;
    private final FileUrlService fileUrlService;
    private final PetDeletionService petDeletionService;

    @Operation(summary = "获取我的猫只详情")
    @GetMapping("/{catId}")
    public Result<MyCatResponse> getMyCat(@PathVariable("catId") Long catId) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        Cat cat = catMapper.selectById(catId);
        if (cat == null) {
            return Result.error(404, "猫只不存在");
        }
        if (!userId.equals(cat.getUserId())) {
            return Result.error(403, "无权限查看");
        }
        MyCatResponse resp = new MyCatResponse();
        resp.setId(cat.getId());
        resp.setName(cat.getName());
        resp.setBreed(cat.getBreed());
        resp.setColor(cat.getColor());
        resp.setGender(cat.getGender());
        resp.setBirthDate(cat.getBirthDate());
        resp.setDescription(cat.getDescription());
        resp.setLatitude(cat.getLatitude());
        resp.setLongitude(cat.getLongitude());
        resp.setAddress(cat.getAddress());
        resp.setStatus(cat.getStatus());
        resp.setRegistrationType(cat.getRegistrationType());
        resp.setCreatedAt(cat.getCreatedAt());
        resp.setUpdatedAt(cat.getUpdatedAt());
        List<CatRegistration> allRegs = catRegistrationMapper.selectAllByCatId(cat.getId());
        if (!allRegs.isEmpty()) {
            resp.setImagePath(fileUrlService.getFileUrl(allRegs.get(0).getFilePath()));
            List<String> paths = allRegs.stream()
                    .map(CatRegistration::getFilePath)
                    .filter(Objects::nonNull)
                    .map(fileUrlService::getFileUrl)
                    .collect(Collectors.toList());
            resp.setImagePaths(paths);
        }
        return Result.success(resp);
    }

    @Operation(summary = "获取我的猫只列表（分页）")
    @GetMapping
    public Result<Page<MyCatResponse>> listMyCats(
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }

        Page<Cat> catPage = new Page<>(page, size);
        Page<Cat> resultPage = catMapper.selectPage(catPage, new LambdaQueryWrapper<Cat>()
                .eq(Cat::getUserId, userId)
                .orderByDesc(Cat::getCreatedAt));

        List<MyCatResponse> resp = new ArrayList<>();
        for (Cat c : resultPage.getRecords()) {
            MyCatResponse item = new MyCatResponse();
            item.setId(c.getId());
            item.setName(c.getName());
            item.setBreed(c.getBreed());
            item.setColor(c.getColor());
            item.setGender(c.getGender());
            item.setBirthDate(c.getBirthDate());
            item.setDescription(c.getDescription());
            item.setLatitude(c.getLatitude());
            item.setLongitude(c.getLongitude());
            item.setAddress(c.getAddress());
            item.setStatus(c.getStatus());
            item.setRegistrationType(c.getRegistrationType());
            item.setCreatedAt(c.getCreatedAt());
            item.setUpdatedAt(c.getUpdatedAt());

            List<CatRegistration> allRegs = catRegistrationMapper.selectAllByCatId(c.getId());
            if (!allRegs.isEmpty()) {
                item.setImagePath(fileUrlService.getFileUrl(allRegs.get(0).getFilePath()));
                List<String> paths = allRegs.stream()
                        .map(CatRegistration::getFilePath)
                        .filter(Objects::nonNull)
                        .map(fileUrlService::getFileUrl)
                        .collect(Collectors.toList());
                item.setImagePaths(paths);
            }
            resp.add(item);
        }

        Page<MyCatResponse> respPage = new Page<>(resultPage.getCurrent(), resultPage.getSize(), resultPage.getTotal());
        respPage.setRecords(resp);
        return Result.success(respPage);
    }

    @Operation(summary = "删除我的猫只")
    @DeleteMapping("/{catId}")
    public Result<?> deleteMyCat(@PathVariable("catId") Long catId) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        Cat cat = catMapper.selectById(catId);
        if (cat == null) {
            return Result.error(404, "猫只不存在");
        }
        if (!userId.equals(cat.getUserId())) {
            return Result.error(403, "无权限操作");
        }
        try {
            petDeletionService.deleteCat(catId);
            return Result.success("删除成功", null);
        } catch (Exception e) {
            return Result.error(500, "删除失败，向量数据未能完成清理: " + e.getMessage());
        }
    }

    @Operation(summary = "编辑我的猫只（仅修改信息）")
    @PutMapping("/{catId}")
    public Result<MyCatResponse> updateMyCat(
            @PathVariable("catId") Long catId,
            @RequestBody CatUpdateRequest request
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        Cat cat = catMapper.selectById(catId);
        if (cat == null) {
            return Result.error(404, "猫只不存在");
        }
        if (!userId.equals(cat.getUserId())) {
            return Result.error(403, "无权限操作");
        }

        if (request.getName() != null && !request.getName().isBlank()) cat.setName(request.getName().trim());
        if (request.getBreed() != null && !request.getBreed().isBlank()) cat.setBreed(request.getBreed().trim());
        if (request.getColor() != null && !request.getColor().isBlank()) cat.setColor(request.getColor().trim());
        if (request.getGender() != null && !request.getGender().isBlank()) cat.setGender(request.getGender().trim());
        if (request.getBirthDate() != null) {
            String birthDate = request.getBirthDate().trim();
            cat.setBirthDate(!birthDate.isEmpty() ? LocalDate.parse(birthDate) : null);
        }
        if (request.getDescription() != null) cat.setDescription(request.getDescription());
        if (request.getLatitude() != null) cat.setLatitude(request.getLatitude());
        if (request.getLongitude() != null) cat.setLongitude(request.getLongitude());
        if (request.getAddress() != null) cat.setAddress(request.getAddress());
        if (request.getStatus() != null && !request.getStatus().isBlank()) cat.setStatus(request.getStatus().trim());

        cat.setUpdatedAt(LocalDateTime.now());
        catMapper.updateById(cat);

        MyCatResponse resp = new MyCatResponse();
        resp.setId(cat.getId());
        resp.setName(cat.getName());
        resp.setBreed(cat.getBreed());
        resp.setColor(cat.getColor());
        resp.setGender(cat.getGender());
        resp.setBirthDate(cat.getBirthDate());
        resp.setDescription(cat.getDescription());
        resp.setLatitude(cat.getLatitude());
        resp.setLongitude(cat.getLongitude());
        resp.setAddress(cat.getAddress());
        resp.setStatus(cat.getStatus());
        resp.setRegistrationType(cat.getRegistrationType());
        resp.setCreatedAt(cat.getCreatedAt());
        resp.setUpdatedAt(cat.getUpdatedAt());

        List<CatRegistration> allRegs = catRegistrationMapper.selectAllByCatId(cat.getId());
        if (!allRegs.isEmpty()) {
            resp.setImagePath(fileUrlService.getFileUrl(allRegs.get(0).getFilePath()));
            List<String> paths = allRegs.stream()
                    .map(CatRegistration::getFilePath)
                    .filter(Objects::nonNull)
                    .map(fileUrlService::getFileUrl)
                    .collect(Collectors.toList());
            resp.setImagePaths(paths);
        }
        return Result.success("更新成功", resp);
    }

    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !authentication.isAuthenticated()) {
            return null;
        }
        String username = authentication.getName();
        if (username == null) {
            return null;
        }
        User user = userMapper.selectByUsername(username);
        return user != null ? user.getId() : null;
    }
}
