package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.Dog;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

@Mapper
public interface DogMapper extends BaseMapper<Dog> {
    
    /**
     * 根据用户ID和犬只名称查询
     */
    @Select("SELECT * FROM dogs WHERE user_id = #{userId} AND name = #{name} AND deleted = 0 ORDER BY created_at DESC LIMIT 1")
    Dog selectByUserIdAndName(@Param("userId") Long userId, @Param("name") String name);
}

