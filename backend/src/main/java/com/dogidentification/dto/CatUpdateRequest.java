package com.dogidentification.dto;

import lombok.Data;

@Data
public class CatUpdateRequest {
    private String name;
    private String breed;
    private String color;
    private String gender;
    private String birthDate;
    private String description;

    private Double latitude;
    private Double longitude;
    private String address;

    private String status;
}
