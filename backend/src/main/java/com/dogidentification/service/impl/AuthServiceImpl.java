package com.dogidentification.service.impl;

import com.dogidentification.common.Result;
import com.dogidentification.config.JwtConfig;
import com.dogidentification.dto.LoginRequest;
import com.dogidentification.dto.PasswordResetCodeRequest;
import com.dogidentification.dto.PasswordResetRequest;
import com.dogidentification.dto.RegisterRequest;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.AuthService;
import com.dogidentification.service.SmsService;
import com.dogidentification.service.UserRoleService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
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
    private final StringRedisTemplate stringRedisTemplate;
    private final SmsService smsService;

    @Override
    @Transactional
    public Result<?> register(RegisterRequest request) {
        // 检查用户名是否已存在
        User existingUser = userMapper.selectByUsername(request.getUsername());
        if (existingUser != null) {
            return Result.error(1001, "用户名已存在");
        }

        // 检查手机号是否已被使用
        User existingByPhone = userMapper.selectByPhone(request.getPhone());
        if (existingByPhone != null) {
            return Result.error(1005, "手机号已被注册");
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
        // 支持用户名或手机号登录
        String account = request.getUsername();
        User user = userMapper.selectByUsername(account);
        if (user == null) {
            user = userMapper.selectByPhone(account);
        }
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

    @Override
    public Result<?> sendPasswordResetCode(PasswordResetCodeRequest request) {
        String phone = request.getPhone();

        // 检查手机号是否已注册
        User user = userMapper.selectByPhone(phone);
        if (user == null) {
            return Result.error(1006, "该手机号未注册");
        }

        String rateKey = "auth:reset:rate:" + phone;
        String codeKey = "auth:reset:code:" + phone;

        // 简单频率限制：60 秒内只能获取一次
        String rateVal = stringRedisTemplate.opsForValue().get(rateKey);
        if (rateVal != null) {
            return Result.error(1007, "请求过于频繁，请稍后再试");
        }

        // 生成 6 位数字验证码
        String code = String.format("%06d", (int) (Math.random() * 1_000_000));

        // 保存验证码，5 分钟有效
        stringRedisTemplate.opsForValue().set(codeKey, code, java.time.Duration.ofMinutes(5));
        // 频率限制 key，60 秒
        stringRedisTemplate.opsForValue().set(rateKey, "1", java.time.Duration.ofSeconds(60));

        // 发送短信（目前为模拟实现）
        String content = "【宠物犬识别】本次重置密码验证码为 " + code + "，5 分钟内有效。若非本人操作请忽略。";
        smsService.sendSms(phone, content);

        return Result.success("验证码已发送", null);
    }

    @Override
    public Result<?> resetPassword(PasswordResetRequest request) {
        String phone = request.getPhone();
        String codeKey = "auth:reset:code:" + phone;

        String cachedCode = stringRedisTemplate.opsForValue().get(codeKey);
        if (cachedCode == null) {
            return Result.error(1008, "验证码已失效，请重新获取");
        }

        if (!cachedCode.equalsIgnoreCase(request.getCode().trim())) {
            return Result.error(1009, "验证码不正确");
        }

        User user = userMapper.selectByPhone(phone);
        if (user == null) {
            return Result.error(1006, "该手机号未注册");
        }

        user.setPassword(passwordEncoder.encode(request.getNewPassword()));
        userMapper.updateById(user);

        // 使用后删除验证码
        stringRedisTemplate.delete(codeKey);

        return Result.success("密码重置成功", null);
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

