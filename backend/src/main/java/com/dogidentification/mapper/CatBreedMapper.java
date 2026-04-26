package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.CatBreed;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface CatBreedMapper extends BaseMapper<CatBreed> {
}
