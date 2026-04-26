package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.dogidentification.common.Result;
import com.dogidentification.dto.SearchRecordResponse;
import com.dogidentification.dto.StatisticsOverviewResponse;
import com.dogidentification.entity.Cat;
import com.dogidentification.entity.Dog;
import com.dogidentification.entity.Registration;
import com.dogidentification.entity.SearchRecord;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.CatMapper;
import com.dogidentification.mapper.DogMapper;
import com.dogidentification.mapper.RegistrationMapper;
import com.dogidentification.mapper.SearchRecordMapper;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.FileUrlService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.List;
import java.util.stream.Collectors;

@Tag(name = "管理员统计", description = "后台数据概览统计接口")
@RestController
@RequestMapping("/admin/statistics")
@RequiredArgsConstructor
public class AdminStatisticsController {

    private final UserMapper userMapper;
    private final DogMapper dogMapper;
    private final CatMapper catMapper;
    private final RegistrationMapper registrationMapper;
    private final SearchRecordMapper searchRecordMapper;
    private final FileUrlService fileUrlService;

    @Operation(summary = "获取后台数据概览", description = "用户数、犬只数、注册记录数、搜索次数等统计")
    @GetMapping("/overview")
    public Result<StatisticsOverviewResponse> getOverview() {
        StatisticsOverviewResponse resp = new StatisticsOverviewResponse();

        // 总用户数
        Long totalUsers = userMapper.selectCount(new LambdaQueryWrapper<User>());
        // 总犬只数 / 猫只数
        Long totalDogs = dogMapper.selectCount(new LambdaQueryWrapper<Dog>());
        Long totalCats = catMapper.selectCount(new LambdaQueryWrapper<Cat>());
        // 注册记录数
        Long totalRegistrations = registrationMapper.selectCount(new LambdaQueryWrapper<Registration>());
        // 搜索总次数
        Long totalSearchRecords = searchRecordMapper.selectCount(new LambdaQueryWrapper<SearchRecord>());

        // 今日搜索次数
        LocalDateTime todayStart = LocalDate.now().atStartOfDay();
        LocalDateTime todayEnd = LocalDateTime.of(LocalDate.now(), LocalTime.MAX);
        Long todaySearchRecords = searchRecordMapper.selectCount(
                new LambdaQueryWrapper<SearchRecord>()
                        .between(SearchRecord::getCreatedAt, todayStart, todayEnd)
        );

        // 成功匹配次数（相似度大于 0.5 且状态 SUCCESS）
        Long totalMatchCount = searchRecordMapper.selectCount(
                new LambdaQueryWrapper<SearchRecord>()
                        .eq(SearchRecord::getStatus, "SUCCESS")
                        .gt(SearchRecord::getTopSimilarity, 0.5)
        );

        resp.setTotalUsers(totalUsers);
        resp.setTotalDogs(totalDogs);
        resp.setTotalCats(totalCats);
        resp.setTotalRegistrations(totalRegistrations);
        resp.setTotalSearchRecords(totalSearchRecords);
        resp.setTodaySearchRecords(todaySearchRecords);
        resp.setTotalMatchCount(totalMatchCount);

        // 最新搜索记录（与首页数据一致）- 取最近 5 条
        List<SearchRecord> latest = searchRecordMapper.selectList(
                new LambdaQueryWrapper<SearchRecord>()
                        .orderByDesc(SearchRecord::getCreatedAt)
                        .last("LIMIT 5")
        );
        List<SearchRecordResponse> records = latest.stream()
                .map(this::toResponse)
                .collect(Collectors.toList());
        resp.setLatestRecords(records);

        return Result.success(resp);
    }

    private SearchRecordResponse toResponse(SearchRecord record) {
        SearchRecordResponse resp = new SearchRecordResponse();
        resp.setId(record.getId());
        resp.setSearchImagePath(fileUrlService.getFileUrl(record.getSearchImagePath()));
        resp.setResultCount(record.getResultCount());
        resp.setTopSimilarity(record.getTopSimilarity());
        resp.setMatchedDogId(record.getMatchedDogId());
        resp.setMatchedDogName(record.getMatchedDogName());

        resp.setMatchedDogImage(fileUrlService.getFileUrl(record.getMatchedDogImage()));

        resp.setMatchedOwnerName(record.getMatchedOwnerName());
        resp.setSearchType(record.getSearchType());
        resp.setStatus(record.getStatus());
        resp.setCreatedAt(record.getCreatedAt());
        return resp;
    }
}

