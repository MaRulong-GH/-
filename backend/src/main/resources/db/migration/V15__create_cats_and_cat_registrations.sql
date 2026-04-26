-- 猫只档案与注册记录（与 dogs / registrations 完全独立）

CREATE TABLE IF NOT EXISTS cats (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL COMMENT '用户ID',
    name VARCHAR(100) NOT NULL COMMENT '猫只名称',
    breed VARCHAR(50) COMMENT '品种',
    color VARCHAR(50) COMMENT '毛色',
    gender VARCHAR(20) DEFAULT 'UNKNOWN' COMMENT '性别 MALE/FEMALE/UNKNOWN',
    birth_date DATE COMMENT '出生日期',
    description VARCHAR(2000) COMMENT '描述',
    latitude DOUBLE COMMENT '纬度',
    longitude DOUBLE COMMENT '经度',
    address VARCHAR(500) COMMENT '地址',
    status VARCHAR(50) DEFAULT 'ACTIVE' COMMENT '状态 ACTIVE/LOST 等',
    registration_type VARCHAR(50) COMMENT '注册来源 USER 等',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_cats_user_id (user_id),
    INDEX idx_cats_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='猫只档案表';

CREATE TABLE IF NOT EXISTS cat_registrations (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    cat_id BIGINT NOT NULL COMMENT '猫只ID',
    registration_type VARCHAR(50) NOT NULL DEFAULT 'IMAGE' COMMENT 'IMAGE/VIDEO/MULTI_IMAGE',
    vector_type VARCHAR(50) DEFAULT 'FRONT' COMMENT 'FRONT/SIDE/NOSE',
    file_path VARCHAR(500) COMMENT '文件路径',
    file_type VARCHAR(64) COMMENT '文件类型',
    file_size BIGINT COMMENT '文件大小(字节)',
    frame_count INT DEFAULT 1,
    vector_id VARCHAR(100) COMMENT 'Milvus向量ID',
    feature_dim INT COMMENT '特征维度',
    status VARCHAR(50) DEFAULT 'PENDING' COMMENT 'PENDING/PROCESSING/SUCCESS/FAILED',
    processing_time INT COMMENT '处理耗时(毫秒)',
    error_message TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_cat_reg_cat_id (cat_id),
    INDEX idx_cat_reg_vector_type (vector_type),
    INDEX idx_cat_reg_status (status),
    CONSTRAINT fk_cat_reg_cat FOREIGN KEY (cat_id) REFERENCES cats (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='猫注册记录表';
