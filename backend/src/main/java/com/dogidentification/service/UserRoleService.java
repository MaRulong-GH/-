package com.dogidentification.service;

import com.dogidentification.entity.Role;

import java.util.List;

public interface UserRoleService {
    /**
     * 获取用户的角色列表
     */
    List<Role> getUserRoles(Long userId);
    
    /**
     * 获取用户的角色代码列表
     */
    List<String> getUserRoleCodes(Long userId);
    
    /**
     * 为用户分配角色
     */
    void assignRole(Long userId, String roleCode);
    
    /**
     * 检查用户是否有指定角色
     */
    boolean hasRole(Long userId, String roleCode);
    
    /**
     * 删除用户的所有角色
     */
    void removeAllRoles(Long userId);
    
    /**
     * 删除用户的指定角色
     */
    void removeRole(Long userId, String roleCode);
}

