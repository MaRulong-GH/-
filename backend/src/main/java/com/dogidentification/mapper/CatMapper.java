package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.Cat;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface CatMapper extends BaseMapper<Cat> {
}
