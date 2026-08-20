package com.dogidentification.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.dto.*;
import com.dogidentification.service.UserService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "用户管理", description = "用户管理接口（管理员）")
@RestController
@RequestMapping("/admin/users")
@RequiredArgsConstructor
public class UserController {

    private final UserService userService;

    @Operation(summary = "分页查询用户列表")
    @GetMapping
    public Result<Page<UserResponse>> getUserList(
            @RequestParam(required = false) String username,
            @RequestParam(required = false) String email,
            @RequestParam(required = false) Integer status,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size
    ) {
        UserQueryRequest request = new UserQueryRequest();
        request.setUsername(username);
        request.setEmail(email);
        request.setStatus(status);
        request.setPage(page);
        request.setSize(size);
        return userService.getUserList(request);
    }

    @Operation(summary = "根据ID获取用户详情")
    @GetMapping("/{id}")
    public Result<UserResponse> getUserById(@PathVariable Long id) {
        return userService.getUserById(id);
    }

    @Operation(summary = "创建用户")
    @PostMapping
    public Result<UserResponse> createUser(@Valid @RequestBody UserCreateRequest request) {
        return userService.createUser(request);
    }

    @Operation(summary = "更新用户")
    @PutMapping("/{id}")
    public Result<UserResponse> updateUser(
            @PathVariable Long id,
            @Valid @RequestBody UserUpdateRequest request
    ) {
        return userService.updateUser(id, request);
    }

    @Operation(summary = "删除用户")
    @DeleteMapping("/{id}")
    public Result<?> deleteUser(@PathVariable Long id) {
        try {
            return userService.deleteUser(id);
        } catch (Exception e) {
            return Result.error(500, "删除失败，关联宠物向量未能完成清理: " + e.getMessage());
        }
    }

    @Operation(summary = "更新用户角色")
    @PutMapping("/{id}/roles")
    public Result<?> updateUserRoles(
            @PathVariable Long id,
            @RequestBody List<String> roleCodes
    ) {
        return userService.updateUserRoles(id, roleCodes);
    }

    @Operation(summary = "启用/禁用用户")
    @PutMapping("/{id}/status")
    public Result<?> updateUserStatus(
            @PathVariable Long id,
            @RequestParam Integer status
    ) {
        return userService.updateUserStatus(id, status);
    }
}

