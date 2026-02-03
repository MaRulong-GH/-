package com.dogidentification.dto;

import lombok.Data;

@Data
public class UserUpdateRequest {
    private String email;
    private String phone;
    private Integer status;
    private String password;  // 可选，如果提供则更新密码
}

