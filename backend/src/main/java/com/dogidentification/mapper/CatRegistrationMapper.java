package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.CatRegistration;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.util.List;

@Mapper
public interface CatRegistrationMapper extends BaseMapper<CatRegistration> {

    @Select("SELECT * FROM cat_registrations WHERE cat_id = #{catId} AND deleted = 0 ORDER BY created_at DESC LIMIT 1")
    CatRegistration selectLatestByCatId(@Param("catId") Long catId);

    @Select("SELECT * FROM cat_registrations WHERE cat_id = #{catId} AND status = 'SUCCESS' AND deleted = 0 ORDER BY created_at DESC")
    List<CatRegistration> selectAllByCatId(@Param("catId") Long catId);
}
