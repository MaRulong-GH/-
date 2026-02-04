package com.dogidentification.dto;

import lombok.Data;
import org.springframework.web.multipart.MultipartFile;

@Data
public class DogRegistrationRequest {
    // 犬只信息
    private String name;
    private String breed;
    private String color;
    private String gender;  // MALE, FEMALE, UNKNOWN
    private String birthDate;  // yyyy-MM-dd
    private String description;
    
    // 注册信息
    private String registrationType;  // IMAGE, VIDEO, MULTI_IMAGE
    private String vectorType;  // NOSE(鼻纹/正面照), BODY(全身照)
    private MultipartFile file;  // 图片或视频文件
}

