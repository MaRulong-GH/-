package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class CatRegistrationResponse {
    private Long registrationId;
    private Long catId;
    private String catName;
    private String registrationType;
    private String status;
    private String vectorId;
    private Integer featureDim;
    private Integer processingTime;
    private LocalDateTime createdAt;
}
