package com.dogidentification.service;

/**
 * 文件URL服务接口
 * 用于将相对路径转换为完整的可访问URL
 */
public interface FileUrlService {

    /**
     * 获取文件的完整访问URL
     * @param relativePath 相对路径（如：userId/yyyy/MM/dd/filename.jpg）
     * @return 完整的访问URL
     */
    String getFileUrl(String relativePath);

    /**
     * 判断是否使用MinIO存储
     * @return 是否使用MinIO
     */
    boolean isMinioEnabled();
}
