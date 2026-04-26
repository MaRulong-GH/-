-- 寻主「流浪猫」自动登记：允许无绑定用户
ALTER TABLE cats MODIFY user_id BIGINT NULL COMMENT '用户ID，NULL 表示寻主流浪登记等';
