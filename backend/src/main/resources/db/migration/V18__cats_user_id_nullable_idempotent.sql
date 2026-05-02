-- 与 V17 相同：部分环境未执行到 V17 时再次放宽 cats.user_id（可重复执行）
ALTER TABLE cats MODIFY user_id BIGINT NULL COMMENT '用户ID，NULL 表示寻主流浪登记等';
