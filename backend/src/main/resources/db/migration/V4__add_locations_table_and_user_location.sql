-- 用户表添加位置字段（经度、纬度、地址）
ALTER TABLE users ADD COLUMN latitude DOUBLE COMMENT '纬度' AFTER phone;
ALTER TABLE users ADD COLUMN longitude DOUBLE COMMENT '经度' AFTER latitude;
ALTER TABLE users ADD COLUMN address VARCHAR(500) COMMENT '详细地址' AFTER longitude;
