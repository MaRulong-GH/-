package com.dogidentification.service.impl;

import com.dogidentification.config.MinioConfig;
import com.dogidentification.service.FileUrlService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

/**
 * 文件URL服务实现
 * 统一返回 "通过 API 服务代理" 的相对路径，前端使用 STATIC_URL/API_BASE_URL 拼接成完整地址。
 * 这样手机/外网客户端只需要能访问 API 服务即可拿到所有图片，不必直连 MinIO。
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class FileUrlServiceImpl implements FileUrlService {

    private final MinioConfig minioConfig;

    @Override
    public String getFileUrl(String relativePath) {
        if (relativePath == null || relativePath.isEmpty()) {
            return "";
        }

        // 已是 API 代理路径（例如搜索记录里存了 getFileUrl 的结果），直接返回，避免再次包一层 /files/proxy/ 导致 404
        if (relativePath.startsWith("/files/proxy/")) {
            return relativePath;
        }
        if (relativePath.startsWith("files/proxy/")) {
            return "/" + relativePath;
        }

        // 兼容历史数据：如果数据库里已经存了完整的 MinIO/HTTP URL，
        // 提取 objectName 部分，重新走代理路径，确保手机可达。
        if (relativePath.startsWith("http://") || relativePath.startsWith("https://")) {
            String extracted = extractObjectNameFromMinioUrl(relativePath);
            if (extracted != null) {
                return buildProxyPath(extracted);
            }
            // 不是 MinIO 的 URL，原样返回（例如外链 HTTPS 图）
            return relativePath;
        }

        String normalizedPath = relativePath.startsWith("/")
                ? relativePath.substring(1)
                : relativePath;

        return buildProxyPath(normalizedPath);
    }

    @Override
    public boolean isMinioEnabled() {
        return minioConfig != null && minioConfig.isEnabled();
    }

    /**
     * 构造代理相对路径（不含 contextPath，因为前端 STATIC_URL 已经包含 /api/v1）。
     * 最终拼接结果形如：http://host:8080/api/v1/files/proxy/2/2026/04/20/xxx.jpg
     */
    private String buildProxyPath(String objectName) {
        return "/files/proxy/" + objectName;
    }

    /**
     * 从 MinIO 完整 URL 中提取 objectName。
     * 例如：http://192.168.24.130:9000/dog-identification/2/2026/04/20/abc.jpg
     *      -> 2/2026/04/20/abc.jpg
     */
    private String extractObjectNameFromMinioUrl(String url) {
        try {
            String bucket = minioConfig != null ? minioConfig.getBucketName() : null;
            if (bucket == null || bucket.isEmpty()) return null;

            String marker = "/" + bucket + "/";
            int idx = url.indexOf(marker);
            if (idx < 0) {
                return null;
            }
            return url.substring(idx + marker.length());
        } catch (Exception e) {
            log.warn("解析MinIO URL失败: {}", url, e);
            return null;
        }
    }
}
