-- 创建数据库
CREATE DATABASE IF NOT EXISTS dog_identification DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE dog_identification;

-- 角色表
CREATE TABLE IF NOT EXISTS roles (
                                     id BIGINT PRIMARY KEY AUTO_INCREMENT,
                                     role_code VARCHAR(50) UNIQUE NOT NULL COMMENT '角色代码',
                                     role_name VARCHAR(100) NOT NULL COMMENT '角色名称',
                                     description VARCHAR(255) COMMENT '角色描述',
                                     status TINYINT DEFAULT 1 COMMENT '状态: 1-启用, 0-禁用',
                                     deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除: 0-未删除, 1-已删除',
                                     created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                     updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                                     INDEX idx_role_code (role_code),
                                     INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色表';

-- 用户表
CREATE TABLE IF NOT EXISTS users (
                                     id BIGINT PRIMARY KEY AUTO_INCREMENT,
                                     username VARCHAR(50) UNIQUE NOT NULL COMMENT '用户名',
                                     password VARCHAR(255) NOT NULL COMMENT '密码(加密)',
                                     email VARCHAR(100) COMMENT '邮箱',
                                     phone VARCHAR(20) COMMENT '手机号',
                                     latitude DOUBLE COMMENT '纬度',
                                     longitude DOUBLE COMMENT '经度',
                                     address VARCHAR(500) COMMENT '详细地址',
                                     status TINYINT DEFAULT 1 COMMENT '状态: 1-正常, 0-禁用',
                                     deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除: 0-未删除, 1-已删除',
                                     created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                     updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                                     INDEX idx_username (username),
                                     INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 用户角色关联表
CREATE TABLE IF NOT EXISTS user_roles (
                                          id BIGINT PRIMARY KEY AUTO_INCREMENT,
                                          user_id BIGINT NOT NULL COMMENT '用户ID',
                                          role_id BIGINT NOT NULL COMMENT '角色ID',
                                          deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除: 0-未删除, 1-已删除',
                                          created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                          UNIQUE KEY uk_user_role (user_id, role_id),
                                          INDEX idx_user_id (user_id),
                                          INDEX idx_role_id (role_id),
                                          FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                                          FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户角色关联表';

-- 犬只档案表
CREATE TABLE IF NOT EXISTS dogs (
                                    id BIGINT PRIMARY KEY AUTO_INCREMENT,
                                    user_id BIGINT NOT NULL COMMENT '用户ID',
                                    name VARCHAR(100) COMMENT '犬只名称',
                                    breed VARCHAR(50) COMMENT '品种',
                                    color VARCHAR(50) COMMENT '毛色',
                                    gender ENUM('MALE', 'FEMALE', 'UNKNOWN') DEFAULT 'UNKNOWN' COMMENT '性别',
                                    birth_date DATE COMMENT '出生日期',
                                    description TEXT COMMENT '描述',
                                    latitude DOUBLE COMMENT '宠物所在纬度',
                                    longitude DOUBLE COMMENT '宠物所在经度',
                                    address VARCHAR(500) COMMENT '宠物所在详细地址',
                                    image_path VARCHAR(500) COMMENT '主照片路径',
                                    status ENUM('ACTIVE', 'LOST', 'FOUND') DEFAULT 'ACTIVE' COMMENT '状态',
                                    deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除: 0-未删除, 1-已删除',
                                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                                    INDEX idx_user_id (user_id),
                                    INDEX idx_status (status),
                                    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='犬只档案表';

-- 如果表已存在，添加 image_path 字段（可选执行）
-- ALTER TABLE dogs ADD COLUMN image_path VARCHAR(500) COMMENT '主照片路径' AFTER description;

-- 注册记录表
CREATE TABLE IF NOT EXISTS registrations (
                                             id BIGINT PRIMARY KEY AUTO_INCREMENT,
                                             dog_id BIGINT NOT NULL COMMENT '犬只ID',
                                             registration_type ENUM('IMAGE', 'VIDEO', 'MULTI_IMAGE') NOT NULL COMMENT '注册类型',
                                             vector_type ENUM('NOSE', 'BODY', 'FRONT', 'SIDE') DEFAULT 'FRONT' COMMENT '向量类型: FRONT-正面照, SIDE-侧面照, NOSE-鼻纹照, BODY-全身照(历史)',
                                             file_path VARCHAR(500) COMMENT '文件路径',
                                             file_type VARCHAR(64) COMMENT '文件类型(MIME)',
                                             file_size BIGINT COMMENT '文件大小(字节)',
                                             frame_count INT DEFAULT 1 COMMENT '帧数/图片数',
                                             vector_id VARCHAR(100) COMMENT 'Milvus向量ID',
                                             feature_dim INT COMMENT '特征维度',
                                             status ENUM('PENDING', 'PROCESSING', 'SUCCESS', 'FAILED') DEFAULT 'PENDING' COMMENT '处理状态',
                                             processing_time INT COMMENT '处理耗时(毫秒)',
                                             error_message TEXT COMMENT '错误信息',
                                             deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除: 0-未删除, 1-已删除',
                                             created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                             updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                                             INDEX idx_dog_id (dog_id),
                                             INDEX idx_vector_id (vector_id),
                                             INDEX idx_vector_type (vector_type),
                                             INDEX idx_status (status),
                                             INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='注册记录表';

-- 搜索记录表
CREATE TABLE IF NOT EXISTS search_logs (
                                           id BIGINT PRIMARY KEY AUTO_INCREMENT,
                                           user_id BIGINT COMMENT '用户ID',
                                           query_image_path VARCHAR(500) COMMENT '查询图片路径',
                                           result_count INT COMMENT '结果数量',
                                           top_k INT DEFAULT 10 COMMENT 'Top-K值',
                                           search_time INT COMMENT '搜索耗时(毫秒)',
                                           created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                                           INDEX idx_user_id (user_id),
                                           INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='搜索记录表';

-- 注意: 用户数据由应用启动时自动初始化，详见 DataInitializer.java
-- 系统会自动创建管理员用户: admin / admin123

