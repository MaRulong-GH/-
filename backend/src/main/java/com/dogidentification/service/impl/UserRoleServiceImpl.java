package com.dogidentification.service.impl;

import com.dogidentification.entity.Role;
import com.dogidentification.entity.UserRole;
import com.dogidentification.mapper.RoleMapper;
import com.dogidentification.mapper.UserRoleMapper;
import com.dogidentification.service.UserRoleService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class UserRoleServiceImpl implements UserRoleService {

    private final UserRoleMapper userRoleMapper;
    private final RoleMapper roleMapper;

    @Override
    public List<Role> getUserRoles(Long userId) {
        List<UserRole> userRoles = userRoleMapper.selectByUserId(userId);
        return userRoles.stream()
                .map(ur -> roleMapper.selectById(ur.getRoleId()))
                .collect(Collectors.toList());
    }

    @Override
    public List<String> getUserRoleCodes(Long userId) {
        return getUserRoles(userId).stream()
                .map(Role::getRoleCode)
                .collect(Collectors.toList());
    }

    @Override
    public void assignRole(Long userId, String roleCode) {
        Role role = roleMapper.selectByRoleCode(roleCode);
        if (role == null) {
            throw new RuntimeException("角色不存在: " + roleCode);
        }
        
        // 检查是否已分配
        List<UserRole> existingRoles = userRoleMapper.selectByUserId(userId);
        boolean alreadyAssigned = existingRoles.stream()
                .anyMatch(ur -> ur.getRoleId().equals(role.getId()));
        
        if (!alreadyAssigned) {
            int restored = userRoleMapper.restoreByUserIdAndRoleId(userId, role.getId());
            if (restored == 0) {
                UserRole userRole = new UserRole();
                userRole.setUserId(userId);
                userRole.setRoleId(role.getId());
                userRole.setCreatedAt(LocalDateTime.now());
                userRoleMapper.insert(userRole);
            }
        }
    }

    @Override
    public boolean hasRole(Long userId, String roleCode) {
        List<String> roleCodes = getUserRoleCodes(userId);
        return roleCodes.contains(roleCode);
    }

    @Override
    public void removeAllRoles(Long userId) {
        userRoleMapper.deleteByUserId(userId);
    }

    @Override
    public void removeRole(Long userId, String roleCode) {
        Role role = roleMapper.selectByRoleCode(roleCode);
        if (role == null) {
            return;
        }
        
        List<UserRole> userRoles = userRoleMapper.selectByUserId(userId);
        userRoles.stream()
                .filter(ur -> ur.getRoleId().equals(role.getId()))
                .forEach(ur -> userRoleMapper.deleteById(ur.getId()));
    }
}

