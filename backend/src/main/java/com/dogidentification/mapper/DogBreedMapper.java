package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.DogBreed;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface DogBreedMapper extends BaseMapper<DogBreed> {
}

