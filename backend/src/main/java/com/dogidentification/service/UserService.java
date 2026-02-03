package com.dogidentification.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.dto.*;

import java.util.List;

public interface UserService {
    /**
     * 分页查询用户列表
     */
    Result<Page<UserResponse>> getUserList(UserQueryRequest request);

    /**
     * 根据ID获取用户详情
     */
    Result<UserResponse> getUserById(Long id);

    /**
     * 创建用户
     */
    Result<UserResponse> createUser(UserCreateRequest request);

    /**
     * 更新用户
     */
    Result<UserResponse> updateUser(Long id, UserUpdateRequest request);

    /**
     * 删除用户
     */
    Result<?> deleteUser(Long id);

    /**
     * 更新用户角色
     */
    Result<?> updateUserRoles(Long id, List<String> roleCodes);

    /**
     * 启用/禁用用户
     */
    Result<?> updateUserStatus(Long id, Integer status);
}

