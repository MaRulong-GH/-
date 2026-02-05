package com.dogidentification.service.impl;

import com.dogidentification.config.MinioConfig;
import com.dogidentification.service.FileUrlService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

/**
 * 文件URL服务实现
 * 根据存储类型（MinIO或本地）返回正确的文件URL
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class FileUrlServiceImpl implements FileUrlService {

    private final MinioConfig minioConfig;

    @Value("${server.port:8080}")
    private int serverPort;

    @Value("${server.servlet.context-path:/api/v1}")
    private String contextPath;

    @Override
    public String getFileUrl(String relativePath) {
        if (relativePath == null || relativePath.isEmpty()) {
            return "";
        }

        // 如果已经是完整URL，直接返回
        if (relativePath.startsWith("http://") || relativePath.startsWith("https://")) {
            return relativePath;
        }

        // 标准化路径：移除开头的斜杠
        String normalizedPath = relativePath.startsWith("/") 
                ? relativePath.substring(1) 
                : relativePath;

        if (isMinioEnabled()) {
            // MinIO URL格式: http://endpoint/bucket/objectName
            String endpoint = minioConfig.getEndpoint();
            String bucketName = minioConfig.getBucketName();
            
            // 确保endpoint没有尾部斜杠
            if (endpoint.endsWith("/")) {
                endpoint = endpoint.substring(0, endpoint.length() - 1);
            }
            
            String fullUrl = String.format("%s/%s/%s", endpoint, bucketName, normalizedPath);
            log.debug("MinIO URL: {} -> {}", relativePath, fullUrl);
            return fullUrl;
        } else {
            // 本地存储URL格式: http://localhost:port/context-path/uploads/path
            // 注意：这里返回相对路径，让前端拼接基础URL
            // 或者返回完整URL：http://localhost:8080/api/v1/uploads/path
            String fullUrl = String.format("http://localhost:%d%s/uploads/%s", 
                    serverPort, contextPath, normalizedPath);
            log.debug("Local URL: {} -> {}", relativePath, fullUrl);
            return fullUrl;
        }
    }

    @Override
    public boolean isMinioEnabled() {
        return minioConfig != null && minioConfig.isEnabled();
    }
}
