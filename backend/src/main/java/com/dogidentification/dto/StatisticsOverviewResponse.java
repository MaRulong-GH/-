package com.dogidentification.dto;

import lombok.Data;

import java.util.List;

@Data
public class StatisticsOverviewResponse {

    private Long totalUsers;
    private Long totalDogs;
    private Long totalRegistrations;
    private Long totalSearchRecords;
    private Long todaySearchRecords;
    private Long totalMatchCount;

    private List<SearchRecordResponse> latestRecords;
}

