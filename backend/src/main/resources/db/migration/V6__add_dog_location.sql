-- 犬只档案表增加位置信息：经度、纬度、详细地址
ALTER TABLE dogs
    ADD COLUMN latitude DOUBLE COMMENT '宠物所在纬度' AFTER description,
    ADD COLUMN longitude DOUBLE COMMENT '宠物所在经度' AFTER latitude,
    ADD COLUMN address VARCHAR(500) COMMENT '宠物所在详细地址' AFTER longitude;

