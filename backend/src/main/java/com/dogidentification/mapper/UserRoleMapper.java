package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.UserRole;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import org.apache.ibatis.annotations.Update;

import java.util.List;

@Mapper
public interface UserRoleMapper extends BaseMapper<UserRole> {
    
    @Select("SELECT * FROM user_roles WHERE user_id = #{userId} AND deleted = 0")
    List<UserRole> selectByUserId(Long userId);

    @Update("UPDATE user_roles SET deleted = 1 WHERE user_id = #{userId} AND deleted = 0")
    int deleteByUserId(Long userId);

    @Update("UPDATE user_roles SET deleted = 0, created_at = CURRENT_TIMESTAMP " +
            "WHERE user_id = #{userId} AND role_id = #{roleId} AND deleted = 1")
    int restoreByUserIdAndRoleId(@Param("userId") Long userId, @Param("roleId") Long roleId);
}

