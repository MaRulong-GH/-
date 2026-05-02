package com.dogidentification.dto;

import lombok.Data;
import org.springframework.web.multipart.MultipartFile;

@Data
public class CatRegistrationRequest {
    private String name;
    private String breed;
    private String color;
    private String gender;
    private String birthDate;
    private String description;

    private Double latitude;
    private Double longitude;
    private String address;
    private String status;
    private String registrationType;
    /** FRONT / SIDE / NOSE；NOSE 为面部特写类型标识（猫仅一套主模型，无独立鼻纹权重） */
    private String vectorType;
    private MultipartFile file;
}
