package com.dogidentification.dto;

import lombok.Data;

@Data
public class UpdateMyProfileRequest {
    private String email;
    private String phone;
    private Double latitude;
    private Double longitude;
    private String address;
    private String password;
}

