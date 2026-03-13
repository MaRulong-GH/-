ALTER TABLE search_records
    ADD COLUMN address VARCHAR(500) COMMENT '搜索时的详细地址' AFTER longitude;
