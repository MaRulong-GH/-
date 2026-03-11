package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;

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

    /**
     * 最新一次注册记录的主文件路径（完整URL）
     */
    private String imagePath;
}

