ALTER TABLE search_records
    ADD COLUMN latitude DOUBLE COMMENT '搜索时的纬度' AFTER matched_owner_name,
    ADD COLUMN longitude DOUBLE COMMENT '搜索时的经度' AFTER latitude;
