package com.dogidentification.dto;

import lombok.Data;

@Data
public class MyProfileResponse {
    private Long id;
    private String username;
    private String email;
    private String phone;
    private Double latitude;
    private Double longitude;
    private String address;
    private String nickname;
}

