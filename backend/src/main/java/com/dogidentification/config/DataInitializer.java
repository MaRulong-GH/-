package com.dogidentification.config;

import com.dogidentification.entity.Role;
import com.dogidentification.entity.User;
import com.dogidentification.entity.UserRole;
import com.dogidentification.mapper.RoleMapper;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.mapper.UserRoleMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;

/**
 * 数据初始化器
 * 在应用启动后自动初始化系统数据
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class DataInitializer implements CommandLineRunner {

    private final UserMapper userMapper;
    private final RoleMapper roleMapper;
    private final UserRoleMapper userRoleMapper;
    private final PasswordEncoder passwordEncoder;

    @Override
    public void run(String... args) {
        log.info("开始初始化系统数据...");
        initRoles();
        initAdminUser();
        log.info("系统数据初始化完成");
    }

    /**
     * 初始化系统角色
     */
    private void initRoles() {
        // 初始化管理员角色
        Role adminRole = roleMapper.selectByRoleCode("ADMIN");
        if (adminRole == null) {
            log.info("创建管理员角色");
            adminRole = new Role();
            adminRole.setRoleCode("ADMIN");
            adminRole.setRoleName("管理员");
            adminRole.setDescription("系统管理员，拥有所有权限");
            adminRole.setStatus(1);
            adminRole.setCreatedAt(LocalDateTime.now());
            adminRole.setUpdatedAt(LocalDateTime.now());
            roleMapper.insert(adminRole);
            log.info("管理员角色创建成功");
        } else {
            log.info("管理员角色已存在，跳过创建");
        }

        // 初始化普通用户角色
        Role userRole = roleMapper.selectByRoleCode("USER");
        if (userRole == null) {
            log.info("创建普通用户角色");
            userRole = new Role();
            userRole.setRoleCode("USER");
            userRole.setRoleName("普通用户");
            userRole.setDescription("普通用户，拥有基础功能权限");
            userRole.setStatus(1);
            userRole.setCreatedAt(LocalDateTime.now());
            userRole.setUpdatedAt(LocalDateTime.now());
            roleMapper.insert(userRole);
            log.info("普通用户角色创建成功");
        } else {
            log.info("普通用户角色已存在，跳过创建");
        }
    }

    /**
     * 初始化管理员用户
     */
    private void initAdminUser() {
        User existingAdmin = userMapper.selectByUsername("admin");

        if (existingAdmin == null) {
            String encodedPassword = passwordEncoder.encode("admin123");
            int restored = userMapper.restoreDeletedByUsername(
                    "admin",
                    encodedPassword,
                    "admin@dogidentification.com"
            );
            if (restored > 0) {
                existingAdmin = userMapper.selectByUsername("admin");
                log.info("已恢复逻辑删除的管理员用户: admin");
            } else {
                log.info("创建管理员用户: admin");
                existingAdmin = new User();
                existingAdmin.setUsername("admin");
                existingAdmin.setPassword(encodedPassword);
                existingAdmin.setEmail("admin@dogidentification.com");
                existingAdmin.setStatus(1);
                existingAdmin.setCreatedAt(LocalDateTime.now());
                existingAdmin.setUpdatedAt(LocalDateTime.now());
                userMapper.insert(existingAdmin);
            }
        } else {
            log.info("管理员用户已存在，跳过创建");
        }

        if (existingAdmin != null) {
            var existingRoles = userRoleMapper.selectByUserId(existingAdmin.getId());
            if (existingRoles.isEmpty()) {
                Role adminRole = roleMapper.selectByRoleCode("ADMIN");
                if (adminRole == null) {
                    log.warn("管理员角色不存在，无法分配角色");
                    return;
                }
                int restored = userRoleMapper.restoreByUserIdAndRoleId(
                        existingAdmin.getId(),
                        adminRole.getId()
                );
                if (restored == 0) {
                    UserRole userRole = new UserRole();
                    userRole.setUserId(existingAdmin.getId());
                    userRole.setRoleId(adminRole.getId());
                    userRole.setCreatedAt(LocalDateTime.now());
                    userRoleMapper.insert(userRole);
                }
                log.info("已为管理员用户恢复或分配管理员角色");
            }
        }
    }
}
