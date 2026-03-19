package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.dto.LoginRequest;
import com.dogidentification.dto.PasswordResetCodeRequest;
import com.dogidentification.dto.PasswordResetRequest;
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

    @Operation(summary = "发送重置密码验证码", description = "向注册手机号发送重置密码验证码")
    @PostMapping("/password/reset-code")
    public Result<?> sendResetCode(@Validated @RequestBody PasswordResetCodeRequest request) {
        return authService.sendPasswordResetCode(request);
    }

    @Operation(summary = "重置密码", description = "校验验证码并重置密码")
    @PostMapping("/password/reset")
    public Result<?> resetPassword(@Validated @RequestBody PasswordResetRequest request) {
        return authService.resetPassword(request);
    }
}

