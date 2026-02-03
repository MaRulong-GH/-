package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.dto.LoginRequest;
import com.dogidentification.dto.RegisterRequest;
import com.dogidentification.service.AuthService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.*;

@Tag(name = "用户认证", description = "用户注册和登录接口")
@RestController
@RequestMapping("/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;

    @Operation(summary = "用户注册", description = "新用户注册接口")
    @PostMapping("/register")
    public Result<?> register(@Validated @RequestBody RegisterRequest request) {
        return authService.register(request);
    }

    @Operation(summary = "用户登录", description = "用户登录接口，返回JWT Token")
    @PostMapping("/login")
    public Result<?> login(@Validated @RequestBody LoginRequest request) {
        return authService.login(request);
    }
}

