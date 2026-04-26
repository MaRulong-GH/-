package com.dogidentification.dto;

import lombok.Data;

import java.util.List;

@Data
public class StatisticsOverviewResponse {

    private Long totalUsers;
    private Long totalDogs;
    /** 注册猫只数（与 totalDogs 相加即为总宠物数） */
    private Long totalCats;
    private Long totalRegistrations;
    private Long totalSearchRecords;
    private Long todaySearchRecords;
    private Long totalMatchCount;

    private List<SearchRecordResponse> latestRecords;
}

