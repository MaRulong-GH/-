package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDateTime;
import java.util.List;

@Data
public class UserResponse {
    private Long id;
    private String username;
    private String email;
    private String phone;
    private Double latitude;
    private Double longitude;
    private String address;
    private Integer status;
    private List<String> roles;  // 用户角色列表
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}

