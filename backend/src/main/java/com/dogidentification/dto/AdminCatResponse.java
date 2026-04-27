package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Data
public class AdminCatResponse {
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
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
    private Long ownerId;
    private String ownerUsername;
    private String ownerPhone;
    private String imagePath;
}
