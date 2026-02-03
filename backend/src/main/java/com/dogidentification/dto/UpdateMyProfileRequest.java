package com.dogidentification.dto;

import lombok.Data;

@Data
public class UpdateMyProfileRequest {
    private String email;
    private String phone;
    private String password;
}

