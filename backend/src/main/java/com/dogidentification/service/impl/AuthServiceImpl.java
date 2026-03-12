package com.dogidentification.service.impl;

import com.dogidentification.common.Result;
import com.dogidentification.config.JwtConfig;
import com.dogidentification.dto.LoginRequest;
import com.dogidentification.dto.RegisterRequest;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.AuthService;
import com.dogidentification.service.UserRoleService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;

@Service
@RequiredArgsConstructor
public class AuthServiceImpl implements AuthService {

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtConfig jwtConfig;
    private final UserRoleService userRoleService;

    @Override
    @Transactional
    public Result<?> register(RegisterRequest request) {
        // 检查用户名是否已存在
        User existingUser = userMapper.selectByUsername(request.getUsername());
        if (existingUser != null) {
            return Result.error(1001, "用户名已存在");
        }

        // 创建新用户
        User user = new User();
        user.setUsername(request.getUsername());
        user.setNickname(request.getNickname());
        user.setPassword(passwordEncoder.encode(request.getPassword()));
        user.setEmail(request.getEmail());
        user.setPhone(request.getPhone());
        user.setLatitude(request.getLatitude());
        user.setLongitude(request.getLongitude());
        user.setAddress(request.getAddress());
        user.setStatus(1);
        user.setCreatedAt(LocalDateTime.now());
        user.setUpdatedAt(LocalDateTime.now());

        userMapper.insert(user);

        // 分配普通用户角色
        userRoleService.assignRole(user.getId(), "USER");

        // 生成JWT Token
        String token = jwtConfig.generateToken(user.getUsername());

        return Result.success("注册成功", new RegisterResponse(user.getId(), user.getUsername(), token));
    }

    @Override
    public Result<?> login(LoginRequest request) {
        // 查找用户
        User user = userMapper.selectByUsername(request.getUsername());
        if (user == null) {
            return Result.error(1002, "用户名或密码错误");
        }

        // 验证密码
        if (!passwordEncoder.matches(request.getPassword(), user.getPassword())) {
            return Result.error(1002, "用户名或密码错误");
        }

        // 检查用户状态
        if (user.getStatus() == 0) {
            return Result.error(1004, "用户已被禁用");
        }

        // 生成JWT Token
        String token = jwtConfig.generateToken(user.getUsername());

        // 获取用户角色
        var roleCodes = userRoleService.getUserRoleCodes(user.getId());
        String primaryRole = roleCodes.isEmpty() ? "USER" : roleCodes.get(0);

        // 构建响应
        UserInfo userInfo = new UserInfo();
        userInfo.setUserId(user.getId());
        userInfo.setUsername(user.getUsername());
        userInfo.setEmail(user.getEmail());
        userInfo.setRole(primaryRole);
        userInfo.setRoles(roleCodes);

        LoginResponse response = new LoginResponse();
        response.setToken(token);
        response.setUserInfo(userInfo);

        return Result.success("登录成功", response);
    }

    // 内部类：注册响应
    public static class RegisterResponse {
        private Long userId;
        private String username;
        private String token;

        public RegisterResponse(Long userId, String username, String token) {
            this.userId = userId;
            this.username = username;
            this.token = token;
        }

        // Getters and Setters
        public Long getUserId() { return userId; }
        public void setUserId(Long userId) { this.userId = userId; }
        public String getUsername() { return username; }
        public void setUsername(String username) { this.username = username; }
        public String getToken() { return token; }
        public void setToken(String token) { this.token = token; }
    }

    // 内部类：登录响应
    public static class LoginResponse {
        private String token;
        private UserInfo userInfo;

        // Getters and Setters
        public String getToken() { return token; }
        public void setToken(String token) { this.token = token; }
        public UserInfo getUserInfo() { return userInfo; }
        public void setUserInfo(UserInfo userInfo) { this.userInfo = userInfo; }
    }

    // 内部类：用户信息
    public static class UserInfo {
        private Long userId;
        private String username;
        private String email;
        private String role;  // 主角色（兼容旧接口）
        private java.util.List<String> roles;  // 所有角色

        // Getters and Setters
        public Long getUserId() { return userId; }
        public void setUserId(Long userId) { this.userId = userId; }
        public String getUsername() { return username; }
        public void setUsername(String username) { this.username = username; }
        public String getEmail() { return email; }
        public void setEmail(String email) { this.email = email; }
        public String getRole() { return role; }
        public void setRole(String role) { this.role = role; }
        public java.util.List<String> getRoles() { return roles; }
        public void setRoles(java.util.List<String> roles) { this.roles = roles; }
    }
}

