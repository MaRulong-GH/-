package com.dogidentification.dto;

import lombok.Data;

@Data
public class DogUpdateRequest {
    private String name;
    private String breed;
    private String color;
    private String gender;
    private String birthDate; // yyyy-MM-dd
    private String description;

    private Double latitude;
    private Double longitude;
    private String address;

    // ACTIVE-在家/正常, LOST-走失
    private String status;
}

