package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.dto.SearchRecordResponse;
import com.dogidentification.entity.SearchRecord;
import com.dogidentification.service.FileUrlService;
import com.dogidentification.service.SearchRecordService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;

@Tag(name = "搜索记录", description = "搜索记录公开查询接口")
@RestController
@RequestMapping("/search/records")
@RequiredArgsConstructor
public class SearchRecordController {

    private final SearchRecordService searchRecordService;
    private final FileUrlService fileUrlService;

    @Operation(summary = "获取最新搜索记录", description = "获取最新N条搜索记录，用于首页轮播展示")
    @GetMapping("/latest")
    public Result<List<SearchRecordResponse>> getLatestRecords(
            @RequestParam(defaultValue = "5") int limit) {
        List<SearchRecord> records = searchRecordService.getLatestRecords(Math.min(limit, 20));
        List<SearchRecordResponse> responses = records.stream()
                .map(this::toResponse)
                .collect(Collectors.toList());
        return Result.success(responses);
    }

    private SearchRecordResponse toResponse(SearchRecord record) {
        SearchRecordResponse resp = new SearchRecordResponse();
        resp.setId(record.getId());
        resp.setSearchImagePath(fileUrlService.getFileUrl(record.getSearchImagePath()));
        resp.setResultCount(record.getResultCount());
        resp.setTopSimilarity(record.getTopSimilarity());
        resp.setMatchedDogId(record.getMatchedDogId());
        resp.setMatchedDogName(record.getMatchedDogName());
        // matchedDogImage 已经是完整URL（从识别结果中存入），直接返回
        String dogImage = record.getMatchedDogImage();
        resp.setMatchedDogImage(dogImage != null && dogImage.startsWith("http")
                ? dogImage
                : fileUrlService.getFileUrl(dogImage));
        resp.setMatchedOwnerName(record.getMatchedOwnerName());
        resp.setSearchType(record.getSearchType());
        resp.setStatus(record.getStatus());
        resp.setCreatedAt(record.getCreatedAt());
        return resp;
    }
}
