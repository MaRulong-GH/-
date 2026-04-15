package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.dto.DogRegistrationRequest;
import com.dogidentification.dto.RegistrationResponse;
import com.dogidentification.service.RegistrationService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.UserMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@Tag(name = "犬只注册", description = "犬只注册接口")
@RestController
@RequestMapping("/registration")
@RequiredArgsConstructor
public class RegistrationController {

    private final RegistrationService registrationService;
    private final UserMapper userMapper;

    @Operation(summary = "注册犬只（图片）", description = "上传图片注册犬只")
    @PostMapping("/dog/image")
    public Result<RegistrationResponse> registerDogWithImage(
            @ModelAttribute DogRegistrationRequest request
    ) {
        // 获取当前登录用户ID
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }

        return registrationService.registerDog(request, userId);
    }

    @Operation(summary = "注册犬只（视频）", description = "上传视频注册犬只")
    @PostMapping("/dog/video")
    public Result<RegistrationResponse> registerDogWithVideo(
            @ModelAttribute DogRegistrationRequest request
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }

        return registrationService.registerDogWithVideo(request, userId);
    }

    @Operation(summary = "追加图片到已有犬只", description = "为已注册的犬只追加新的识别图片")
    @PostMapping("/dog/{dogId}/add-image")
    public Result<RegistrationResponse> addImageToDog(
            @PathVariable Long dogId,
            @ModelAttribute DogRegistrationRequest request
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        return registrationService.addImageToDog(dogId, request, userId);
    }

    @Operation(summary = "注册犬只（多图）", description = "上传多张图片注册犬只，一只狗对应多条识别记录")
    @PostMapping("/dog/multi-image")
    public Result<RegistrationResponse> registerDogWithMultiImages(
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
        return registrationService.registerDogWithMultiImages(name, breed, color, gender, birthDate, description, status, latitude, longitude, address, files, vectorTypes, userId);
    }

    /**
     * 获取当前登录用户ID
     */
    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !authentication.isAuthenticated()) {
            return null;
        }
        
        // 从Authentication中获取用户名
        String username = authentication.getName();
        if (username == null) {
            return null;
        }
        
        // 根据用户名查询用户ID
        User user = userMapper.selectByUsername(username);
        return user != null ? user.getId() : null;
    }
}

