ALTER TABLE users
    ADD COLUMN nickname VARCHAR(50) COMMENT '用户昵称' AFTER username;
