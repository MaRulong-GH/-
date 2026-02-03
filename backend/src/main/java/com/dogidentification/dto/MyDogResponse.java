package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Data
public class MyDogResponse {
    private Long id;
    private String name;
    private String breed;
    private String color;
    private String gender;
    private LocalDate birthDate;
    private String description;
    private String status;
    private String imagePath;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}

