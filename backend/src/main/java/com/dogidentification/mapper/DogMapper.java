package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.Dog;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface DogMapper extends BaseMapper<Dog> {
}

