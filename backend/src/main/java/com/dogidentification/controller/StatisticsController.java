package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.dogidentification.common.Result;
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
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;

@Tag(name = "公共统计", description = "App/门户使用的公开统计接口")
@RestController
@RequestMapping("/statistics")
@RequiredArgsConstructor
public class StatisticsController {

    private final UserMapper userMapper;
    private final DogMapper dogMapper;
    private final CatMapper catMapper;
    private final RegistrationMapper registrationMapper;
    private final SearchRecordMapper searchRecordMapper;

    @Operation(summary = "获取公共数据概览", description = "总用户数、注册犬/猫数量、累计搜索次数、成功匹配次数等")
    @GetMapping("/overview")
    public Result<StatisticsOverviewResponse> getPublicOverview() {
        StatisticsOverviewResponse resp = new StatisticsOverviewResponse();

        Long totalUsers = userMapper.selectCount(new LambdaQueryWrapper<User>());
        Long totalDogs = dogMapper.selectCount(new LambdaQueryWrapper<Dog>());
        Long totalCats = catMapper.selectCount(new LambdaQueryWrapper<Cat>());
        Long totalRegistrations = registrationMapper.selectCount(new LambdaQueryWrapper<Registration>());
        Long totalSearchRecords = searchRecordMapper.selectCount(new LambdaQueryWrapper<SearchRecord>());

        LocalDateTime todayStart = LocalDate.now().atStartOfDay();
        LocalDateTime todayEnd = LocalDateTime.of(LocalDate.now(), LocalTime.MAX);
        Long todaySearchRecords = searchRecordMapper.selectCount(
                new LambdaQueryWrapper<SearchRecord>()
                        .between(SearchRecord::getCreatedAt, todayStart, todayEnd)
        );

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

        // App 端这里只需要数字，不返回 latestRecords
        resp.setLatestRecords(null);

        return Result.success(resp);
    }
}

