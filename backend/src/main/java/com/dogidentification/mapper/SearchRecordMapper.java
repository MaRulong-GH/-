package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.SearchRecord;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface SearchRecordMapper extends BaseMapper<SearchRecord> {
}
