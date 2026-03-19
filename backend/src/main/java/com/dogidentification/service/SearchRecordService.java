package com.dogidentification.service;

import com.dogidentification.entity.SearchRecord;

import java.util.List;

public interface SearchRecordService {

    void saveRecord(SearchRecord record);

    List<SearchRecord> getLatestRecords(int limit);
}
