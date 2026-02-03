package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class RegistrationResponse {
    private Long registrationId;
    private Long dogId;
    private String dogName;
    private String registrationType;
    private String status;
    private String vectorId;
    private Integer featureDim;
    private Integer processingTime;
    private LocalDateTime createdAt;
}

