package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

/**
 * 管理员后台犬只列表返回对象
 */
@Data
public class AdminDogResponse {

    private Long id;
    private String name;
    private String breed;
    private String color;
    private String gender;
    private LocalDate birthDate;
    private Double latitude;
    private Double longitude;
    private String address;
    private String status;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    private Long ownerId;
    private String ownerUsername;
    private String ownerPhone;

    /** 最新一张注册照（完整 URL，兼容） */
    private String imagePath;
    /** 该犬只全部注册照 */
    private List<String> imagePaths;
}

