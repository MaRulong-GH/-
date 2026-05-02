package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.dto.CatRegistrationRequest;
import com.dogidentification.dto.CatRegistrationResponse;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.CatRegistrationService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@Tag(name = "猫只注册", description = "猫只注册接口（与犬只注册路径完全独立）")
@RestController
@RequestMapping("/registration/cat")
@RequiredArgsConstructor
public class CatRegistrationController {

    private final CatRegistrationService catRegistrationService;
    private final UserMapper userMapper;

    @Operation(summary = "注册猫只（图片）")
    @PostMapping("/image")
    public Result<CatRegistrationResponse> registerCatWithImage(
            @ModelAttribute CatRegistrationRequest request
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        return catRegistrationService.registerCat(request, userId);
    }

    @Operation(summary = "注册猫只（视频）")
    @PostMapping("/video")
    public Result<CatRegistrationResponse> registerCatWithVideo(
            @ModelAttribute CatRegistrationRequest request
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        return catRegistrationService.registerCatWithVideo(request, userId);
    }

    @Operation(summary = "追加图片到已有猫只")
    @PostMapping("/{catId}/add-image")
    public Result<CatRegistrationResponse> addImageToCat(
            @PathVariable Long catId,
            @ModelAttribute CatRegistrationRequest request
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        return catRegistrationService.addImageToCat(catId, request, userId);
    }

    @Operation(summary = "注册猫只（多图）")
    @PostMapping("/multi-image")
    public Result<CatRegistrationResponse> registerCatWithMultiImages(
            @RequestParam String name,
            @RequestParam(required = false) String breed,
            @RequestParam(required = false) String color,
            @RequestParam(required = false) String gender,
            @RequestParam(required = false) String birthDate,
            @RequestParam(required = false) String description,
            @RequestParam(required = false) String status,
            @RequestParam(required = false) Double latitude,
            @RequestParam(required = false) Double longitude,
            @RequestParam(required = false) String address,
            @RequestParam("files") MultipartFile[] files,
            @RequestParam("vectorTypes") String[] vectorTypes
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        if (files == null || files.length == 0 || vectorTypes == null || vectorTypes.length != files.length) {
            return Result.error(400, "请上传至少一张照片，且每张照片需指定向量类型");
        }
        return catRegistrationService.registerCatWithMultiImages(
                name, breed, color, gender, birthDate, description, status,
                latitude, longitude, address, files, vectorTypes, userId
        );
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
