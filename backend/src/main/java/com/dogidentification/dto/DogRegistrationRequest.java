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
    private Double latitude;
    private Double longitude;
    private String address;
    /**
     * 宠物状态
     * ACTIVE-在家/正常
     * LOST-走失
     */
    private String status;
    private String registrationType;  // IMAGE, VIDEO, MULTI_IMAGE
    private String vectorType;  // FRONT(正面照), SIDE(侧面照), NOSE(鼻纹照)
    private MultipartFile file;  // 图片或视频文件
}

