package com.dogidentification.service;

import com.dogidentification.common.Result;
import com.dogidentification.dto.LoginRequest;
import com.dogidentification.dto.PasswordResetCodeRequest;
import com.dogidentification.dto.PasswordResetRequest;
import com.dogidentification.dto.RegisterRequest;

public interface AuthService {
    Result<?> register(RegisterRequest request);
    Result<?> login(LoginRequest request);

    /**
     * 发送忘记密码验证码到注册手机号。
     */
    Result<?> sendPasswordResetCode(PasswordResetCodeRequest request);

    /**
     * 校验验证码并重置密码。
     */
    Result<?> resetPassword(PasswordResetRequest request);
}

