package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.dto.MyProfileResponse;
import com.dogidentification.dto.UpdateMyProfileRequest;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.UserMapper;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;

@Tag(name = "用户-个人信息", description = "用户个人信息查询与修改")
@RestController
@RequestMapping("/user")
@RequiredArgsConstructor
public class UserSelfController {

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;

    @Operation(summary = "获取我的信息")
    @GetMapping("/me")
    public Result<MyProfileResponse> me() {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        User user = userMapper.selectById(userId);
        if (user == null) {
            return Result.error(404, "用户不存在");
        }
        MyProfileResponse resp = new MyProfileResponse();
        resp.setId(user.getId());
        resp.setUsername(user.getUsername());
        resp.setEmail(user.getEmail());
        resp.setPhone(user.getPhone());
        resp.setLatitude(user.getLatitude());
        resp.setLongitude(user.getLongitude());
        resp.setAddress(user.getAddress());
        resp.setNickname(user.getNickname());
        return Result.success("获取成功", resp);
    }

    @Operation(summary = "更新我的信息")
    @PutMapping("/me")
    public Result<MyProfileResponse> updateMe(@RequestBody UpdateMyProfileRequest request) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        User user = userMapper.selectById(userId);
        if (user == null) {
            return Result.error(404, "用户不存在");
        }

        if (request.getEmail() != null) {
            user.setEmail(request.getEmail());
        }
        if (request.getPhone() != null) {
            user.setPhone(request.getPhone());
        }
        if (request.getLatitude() != null) {
            user.setLatitude(request.getLatitude());
        }
        if (request.getLongitude() != null) {
            user.setLongitude(request.getLongitude());
        }
        if (request.getAddress() != null) {
            user.setAddress(request.getAddress());
        }
        if (request.getPassword() != null && !request.getPassword().isBlank()) {
            user.setPassword(passwordEncoder.encode(request.getPassword()));
        }
        user.setUpdatedAt(LocalDateTime.now());
        userMapper.updateById(user);

        MyProfileResponse resp = new MyProfileResponse();
        resp.setId(user.getId());
        resp.setUsername(user.getUsername());
        resp.setEmail(user.getEmail());
        resp.setPhone(user.getPhone());
        resp.setLatitude(user.getLatitude());
        resp.setLongitude(user.getLongitude());
        resp.setAddress(user.getAddress());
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

