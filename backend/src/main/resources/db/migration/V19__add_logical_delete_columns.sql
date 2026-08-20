-- 为所有 MyBatis-Plus 实体表增加统一逻辑删除标记。
-- 0/false 表示有效，1/true 表示已删除。
--
-- 部分 MySQL 版本不支持 `ADD COLUMN IF NOT EXISTS`，因此先通过
-- information_schema 判断字段是否存在，再动态执行 ALTER TABLE。

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'roles' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `roles` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `users` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'user_roles' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `user_roles` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'dogs' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `dogs` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'registrations' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `registrations` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'search_records' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `search_records` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'dog_breeds' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `dog_breeds` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'cats' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `cats` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'cat_registrations' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `cat_registrations` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = IF(
    EXISTS(
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'cat_breeds' AND COLUMN_NAME = 'deleted'
    ),
    'SELECT 1',
    'ALTER TABLE `cat_breeds` ADD COLUMN `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT ''逻辑删除: 0-未删除, 1-已删除'''
);
PREPARE ddl_stmt FROM @ddl_sql;
EXECUTE ddl_stmt;
DEALLOCATE PREPARE ddl_stmt;

SET @ddl_sql = NULL;
