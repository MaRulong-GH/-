-- V2: 数据库结构升级
-- 执行前请确保backup数据库

-- 1. 为 dogs 表添加 image_path 字段
ALTER TABLE dogs ADD COLUMN IF NOT EXISTS image_path VARCHAR(500) COMMENT '主照片路径' AFTER description;

-- 2. 为 registrations 表添加 vector_type 字段
ALTER TABLE registrations ADD COLUMN IF NOT EXISTS vector_type ENUM('NOSE', 'BODY') DEFAULT 'BODY' COMMENT '向量类型: NOSE-鼻纹/正面照, BODY-全身照' AFTER registration_type;

-- 3. 添加 vector_type 索引
ALTER TABLE registrations ADD INDEX idx_vector_type (vector_type);

-- 4. 修改 registrations 表的 vector_id 和 feature_dim 允许为空
ALTER TABLE registrations MODIFY COLUMN vector_id VARCHAR(100) COMMENT 'Milvus向量ID';
ALTER TABLE registrations MODIFY COLUMN feature_dim INT COMMENT '特征维度';
