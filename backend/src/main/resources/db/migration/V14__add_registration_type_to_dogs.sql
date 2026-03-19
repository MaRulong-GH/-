ALTER TABLE dogs
    ADD COLUMN registration_type VARCHAR(20) NOT NULL DEFAULT 'USER' COMMENT '注册类型: USER-用户注册, STRANGER-路人寻主注册' AFTER status;
