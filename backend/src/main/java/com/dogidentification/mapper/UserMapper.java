package com.dogidentification.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.dogidentification.entity.User;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import org.apache.ibatis.annotations.Update;

@Mapper
public interface UserMapper extends BaseMapper<User> {
    
    @Select("SELECT * FROM users WHERE username = #{username} AND deleted = 0")
    User selectByUsername(String username);

    @Select("SELECT * FROM users WHERE phone = #{phone} AND deleted = 0")
    User selectByPhone(String phone);

    @Update("UPDATE users SET deleted = 0, password = #{password}, email = #{email}, " +
            "status = 1, updated_at = CURRENT_TIMESTAMP " +
            "WHERE username = #{username} AND deleted = 1")
    int restoreDeletedByUsername(
            @Param("username") String username,
            @Param("password") String password,
            @Param("email") String email
    );
}

