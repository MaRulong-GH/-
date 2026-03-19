package com.dogidentification.dto;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class SearchRecordResponse {
    private Long id;
    private String searchImagePath;
    private Integer resultCount;
    private Double topSimilarity;
    private Long matchedDogId;
    private String matchedDogName;
    private String matchedDogImage;
    private String matchedOwnerName;
    private String searchType;
    private String status;
    private LocalDateTime createdAt;
}
