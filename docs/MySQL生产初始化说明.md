# MySQL 生产测试初始化说明

当前仓库的 `backend/src/main/resources/db/migration/` 目录只有 V2-V18 增量脚本，没有可自动执行的 Flyway/Liquibase 集成，也没有 V1 基线脚本。生产测试新库初始化请使用脚本：

```bash
bash scripts/init-production-mysql.sh
```

## 使用方式

在服务器仓库根目录执行：

```bash
MYSQL_HOST=127.0.0.1 \
MYSQL_PORT=3306 \
MYSQL_USER=root \
MYSQL_PASSWORD='CHANGE_ME_ROOT_PASSWORD' \
MYSQL_DATABASE=dog_identification \
bash scripts/init-production-mysql.sh
```

脚本会先执行 `docker/mysql/init.sql` 创建数据库和基础表，再按当前表结构需要执行增量 SQL。

## 为什么跳过 V4 和 V9

- `V4__add_locations_table_and_user_location.sql` 会给 `users` 增加 `latitude`、`longitude`、`address`，但这些字段已经存在于 `docker/mysql/init.sql`，直接执行会报重复字段。
- `V9__add_unique_username_index.sql` 会给 `users.username` 增加唯一约束，但 `docker/mysql/init.sql` 已经把 `username` 定义为 `UNIQUE`。

因此生产测试初始化脚本会跳过这两个增量，避免新库初始化失败。

## 初始化后检查

```bash
mysql -h127.0.0.1 -uroot -p dog_identification -e "SHOW TABLES;"
mysql -h127.0.0.1 -uroot -p dog_identification -e "DESC users;"
mysql -h127.0.0.1 -uroot -p dog_identification -e "DESC dogs;"
mysql -h127.0.0.1 -uroot -p dog_identification -e "DESC registrations;"
mysql -h127.0.0.1 -uroot -p dog_identification -e "DESC search_records;"
mysql -h127.0.0.1 -uroot -p dog_identification -e "DESC cats;"
mysql -h127.0.0.1 -uroot -p dog_identification -e "DESC cat_registrations;"
mysql -h127.0.0.1 -uroot -p dog_identification -e "DESC dog_breeds;"
mysql -h127.0.0.1 -uroot -p dog_identification -e "DESC cat_breeds;"
```

## 注意

该脚本面向“生产测试新库初始化”。如果数据库已经有业务数据，请先备份，再按实际缺失字段逐个执行迁移，不能直接重复运行整套初始化脚本。
