package com.dogidentification.service;

import org.springframework.web.multipart.MultipartFile;

import java.io.InputStream;

/**
 * MinIO文件存储服务接口
 */
public interface MinioService {

    /**
     * 上传文件
     * @param file 文件
     * @param userId 用户ID
     * @return 文件访问URL
     */
    String uploadFile(MultipartFile file, Long userId);

    /**
     * 上传文件（指定对象名）
     * @param file 文件
     * @param objectName 对象名
     * @return 文件访问URL
     */
    String uploadFile(MultipartFile file, String objectName);

    /**
     * 获取文件URL
     * @param objectName 对象名
     * @return 完整URL
     */
    String getFileUrl(String objectName);

    /**
     * 删除文件
     * @param objectName 对象名
     */
    void deleteFile(String objectName);

    /**
     * 检查文件是否存在
     * @param objectName 对象名
     * @return 是否存在
     */
    boolean fileExists(String objectName);

    /**
     * 获取文件流
     * @param objectName 对象名
     * @return 输入流
     */
    InputStream getFileStream(String objectName);

    /**
     * 是否启用MinIO
     * @return 是否启用
     */
    boolean isEnabled();
}
