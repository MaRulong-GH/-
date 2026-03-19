-- 扩展 vector_type 枚举：FRONT(正面照), SIDE(侧面照), NOSE(鼻纹照)
-- 保留旧值 BODY 兼容历史数据
ALTER TABLE registrations
    MODIFY COLUMN vector_type ENUM('NOSE', 'BODY', 'FRONT', 'SIDE') DEFAULT 'FRONT'
    COMMENT '向量类型: FRONT-正面照, SIDE-侧面照, NOSE-鼻纹照, BODY-全身照(历史)';
