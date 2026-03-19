CREATE TABLE search_records (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT COMMENT '搜索用户ID（路人搜索时为空）',
    search_image_path VARCHAR(500) COMMENT '搜索时上传的图片路径',
    result_count INT DEFAULT 0 COMMENT '匹配结果数量',
    top_similarity DOUBLE COMMENT '最高相似度',
    matched_dog_id BIGINT COMMENT '最匹配的犬只ID',
    matched_dog_name VARCHAR(100) COMMENT '最匹配的犬只名称',
    matched_dog_image VARCHAR(500) COMMENT '最匹配的犬只图片路径',
    matched_owner_name VARCHAR(100) COMMENT '最匹配的主人名称',
    search_type VARCHAR(20) DEFAULT 'IMAGE' COMMENT '搜索类型：IMAGE / VIDEO',
    status VARCHAR(20) DEFAULT 'SUCCESS' COMMENT '搜索状态：SUCCESS / FAILED / NO_MATCH',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_created_at (created_at),
    INDEX idx_user_id (user_id)
) COMMENT '搜索记录表';
