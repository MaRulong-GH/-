package com.dogidentification.dto;

import lombok.Data;

@Data
public class UserUpdateRequest {
    private String email;
    private String phone;
    private Double latitude;
    private Double longitude;
    private String address;
    private Integer status;
    private String password;
}

