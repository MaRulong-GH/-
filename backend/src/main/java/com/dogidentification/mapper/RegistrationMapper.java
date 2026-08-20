package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.Registration;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import org.apache.ibatis.annotations.Mapper;

import java.util.List;

@Mapper
public interface RegistrationMapper extends BaseMapper<Registration> {

    @Select("SELECT * FROM registrations WHERE dog_id = #{dogId} AND deleted = 0 ORDER BY created_at DESC LIMIT 1")
    Registration selectLatestByDogId(@Param("dogId") Long dogId);

    @Select("SELECT * FROM registrations WHERE dog_id = #{dogId} AND status = 'SUCCESS' AND deleted = 0 ORDER BY created_at ASC")
    List<Registration> selectAllByDogId(@Param("dogId") Long dogId);
}

