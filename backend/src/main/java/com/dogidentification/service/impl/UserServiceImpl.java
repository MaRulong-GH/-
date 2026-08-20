package com.dogidentification.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.dto.*;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.UserRoleService;
import com.dogidentification.service.PetDeletionService;
import com.dogidentification.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class UserServiceImpl implements UserService {

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final UserRoleService userRoleService;
    private final PetDeletionService petDeletionService;

    @Override
    public Result<Page<UserResponse>> getUserList(UserQueryRequest request) {
        Page<User> page = new Page<>(request.getPage(), request.getSize());
        
        LambdaQueryWrapper<User> queryWrapper = new LambdaQueryWrapper<>();
        
        if (StringUtils.hasText(request.getUsername())) {
            queryWrapper.like(User::getUsername, request.getUsername());
        }
        if (StringUtils.hasText(request.getEmail())) {
            queryWrapper.like(User::getEmail, request.getEmail());
        }
        if (request.getStatus() != null) {
            queryWrapper.eq(User::getStatus, request.getStatus());
        }
        
        queryWrapper.orderByDesc(User::getCreatedAt);
        
        Page<User> userPage = userMapper.selectPage(page, queryWrapper);
        
        // 转换为响应对象
        Page<UserResponse> responsePage = new Page<>(userPage.getCurrent(), userPage.getSize(), userPage.getTotal());
        List<UserResponse> userResponses = userPage.getRecords().stream()
                .map(this::convertToResponse)
                .collect(Collectors.toList());
        responsePage.setRecords(userResponses);
        return Result.success(responsePage);
    }

    @Override
    public Result<UserResponse> getUserById(Long id) {
        User user = userMapper.selectById(id);
        if (user == null) {
            return Result.error(2001, "用户不存在");
        }
        return Result.success(convertToResponse(user));
    }

    @Override
    @Transactional
    public Result<UserResponse> createUser(UserCreateRequest request) {
        // 检查用户名是否已存在
        User existingUser = userMapper.selectByUsername(request.getUsername());
        if (existingUser != null) {
            return Result.error(1001, "用户名已存在");
        }

        // 创建用户
        User user = new User();
        user.setUsername(request.getUsername());
        user.setPassword(passwordEncoder.encode(request.getPassword()));
        user.setEmail(request.getEmail());
        user.setPhone(request.getPhone());
        user.setLatitude(request.getLatitude());
        user.setLongitude(request.getLongitude());
        user.setAddress(request.getAddress());
        user.setStatus(request.getStatus() != null ? request.getStatus() : 1);
        user.setCreatedAt(LocalDateTime.now());
        user.setUpdatedAt(LocalDateTime.now());

        userMapper.insert(user);

        // 分配角色
        if (StringUtils.hasText(request.getRoleCode())) {
            userRoleService.assignRole(user.getId(), request.getRoleCode());
        } else {
            userRoleService.assignRole(user.getId(), "USER");
        }

        return Result.success("创建成功", convertToResponse(user));
    }

    @Override
    @Transactional
    public Result<UserResponse> updateUser(Long id, UserUpdateRequest request) {
        User user = userMapper.selectById(id);
        if (user == null) {
            return Result.error(2001, "用户不存在");
        }

        // 更新字段
        if (StringUtils.hasText(request.getEmail())) {
            user.setEmail(request.getEmail());
        }
        if (StringUtils.hasText(request.getPhone())) {
            user.setPhone(request.getPhone());
        }
        if (request.getLatitude() != null) {
            user.setLatitude(request.getLatitude());
        }
        if (request.getLongitude() != null) {
            user.setLongitude(request.getLongitude());
        }
        if (request.getAddress() != null) {
            user.setAddress(request.getAddress());
        }
        if (request.getStatus() != null) {
            user.setStatus(request.getStatus());
        }
        if (StringUtils.hasText(request.getPassword())) {
            user.setPassword(passwordEncoder.encode(request.getPassword()));
        }
        user.setUpdatedAt(LocalDateTime.now());

        userMapper.updateById(user);

        return Result.success("更新成功", convertToResponse(user));
    }

    @Override
    @Transactional
    public Result<?> deleteUser(Long id) {
        User user = userMapper.selectById(id);
        if (user == null) {
            return Result.error(2001, "用户不存在");
        }

        // 物理删除关联向量，逻辑删除宠物、注册记录与搜索记录
        petDeletionService.deletePetsByUserId(id);

        // 逻辑删除用户角色关联
        userRoleService.removeAllRoles(id);

        // 逻辑删除用户
        userMapper.deleteById(id);

        return Result.success("删除成功");
    }

    @Override
    @Transactional
    public Result<?> updateUserRoles(Long id, List<String> roleCodes) {
        User user = userMapper.selectById(id);
        if (user == null) {
            return Result.error(2001, "用户不存在");
        }

        // 先删除所有角色
        userRoleService.removeAllRoles(id);
        
        // 重新分配角色
        for (String roleCode : roleCodes) {
            userRoleService.assignRole(id, roleCode);
        }

        return Result.success("角色更新成功");
    }

    @Override
    @Transactional
    public Result<?> updateUserStatus(Long id, Integer status) {
        User user = userMapper.selectById(id);
        if (user == null) {
            return Result.error(2001, "用户不存在");
        }

        user.setStatus(status);
        user.setUpdatedAt(LocalDateTime.now());
        userMapper.updateById(user);

        return Result.success("状态更新成功");
    }

    /**
     * 转换为响应对象
     */
    private UserResponse convertToResponse(User user) {
        UserResponse response = new UserResponse();
        response.setId(user.getId());
        response.setUsername(user.getUsername());
        response.setEmail(user.getEmail());
        response.setPhone(user.getPhone());
        response.setLatitude(user.getLatitude());
        response.setLongitude(user.getLongitude());
        response.setAddress(user.getAddress());
        response.setStatus(user.getStatus());
        response.setCreatedAt(user.getCreatedAt());
        response.setUpdatedAt(user.getUpdatedAt());
        
        // 获取用户角色
        List<String> roles = userRoleService.getUserRoleCodes(user.getId());
        response.setRoles(roles);
        
        return response;
    }
}

