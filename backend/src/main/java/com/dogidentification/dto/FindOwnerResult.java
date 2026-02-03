package com.dogidentification.dto;

import lombok.Data;

/**
 * 寻找主人搜索结果 DTO
 */
@Data
public class FindOwnerResult {

    private Long dogId;
    private String dogName;
    private String breed;
    private String color;
    private String status;
    private String dogImagePath;
    private Double similarity;

    private Long ownerId;
    private String ownerName;
    private String ownerPhone;
    private String ownerEmail;
}

