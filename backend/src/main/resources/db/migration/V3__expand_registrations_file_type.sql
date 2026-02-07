-- 扩展 file_type 长度，避免完整 MIME 类型（如 application/octet-stream）被截断
ALTER TABLE registrations MODIFY COLUMN file_type VARCHAR(64) COMMENT '文件类型(MIME子类型或完整类型)';
