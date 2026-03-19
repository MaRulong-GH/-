package com.dogidentification.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.dogidentification.entity.SearchRecord;
import com.dogidentification.mapper.SearchRecordMapper;
import com.dogidentification.service.SearchRecordService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;

import java.util.List;

@Slf4j
@Service
@RequiredArgsConstructor
public class SearchRecordServiceImpl implements SearchRecordService {

    private final SearchRecordMapper searchRecordMapper;

    @Async
    @Override
    public void saveRecord(SearchRecord record) {
        try {
            searchRecordMapper.insert(record);
            log.info("搜索记录已保存, id={}", record.getId());
        } catch (Exception e) {
            log.error("保存搜索记录失败", e);
        }
    }

    @Override
    public List<SearchRecord> getLatestRecords(int limit) {
        LambdaQueryWrapper<SearchRecord> wrapper = new LambdaQueryWrapper<>();
        wrapper.orderByDesc(SearchRecord::getCreatedAt)
               .last("LIMIT " + limit);
        return searchRecordMapper.selectList(wrapper);
    }
}
