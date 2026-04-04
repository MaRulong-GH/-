package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@Data
public class MyDogResponse {
    private Long id;
    private String name;
    private String breed;
    private String color;
    private String gender;
    private LocalDate birthDate;
    private String description;
    private Double latitude;
    private Double longitude;
    private String address;
    private String status;
    private String registrationType;
    /** 最新一张注册图片（兼容旧版） */
    private String imagePath;
    /** 该犬只所有注册图片 */
    private List<String> imagePaths;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}

