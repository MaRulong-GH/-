package com.dogidentification.service;

import com.dogidentification.common.Result;
import com.dogidentification.dto.LoginRequest;
import com.dogidentification.dto.RegisterRequest;

public interface AuthService {
    Result<?> register(RegisterRequest request);
    Result<?> login(LoginRequest request);
}

