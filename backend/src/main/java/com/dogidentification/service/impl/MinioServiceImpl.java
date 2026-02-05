package com.dogidentification.service.impl;

import com.dogidentification.config.MinioConfig;
import com.dogidentification.service.MinioService;
import io.minio.*;
import io.minio.errors.ErrorResponseException;
import io.minio.http.Method;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import jakarta.annotation.PostConstruct;
import java.io.InputStream;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

/**
 * MinIO文件存储服务实现
 */
@Slf4j
@Service
public class MinioServiceImpl implements MinioService {

    private final MinioConfig minioConfig;
    private final MinioClient minioClient;

    public MinioServiceImpl(MinioConfig minioConfig, 
                           @org.springframework.lang.Nullable MinioClient minioClient) {
        this.minioConfig = minioConfig;
        this.minioClient = minioClient;
    }

    /**
     * 初始化：确保存储桶存在
     */
    @PostConstruct
    public void init() {
        if (!minioConfig.isEnabled() || minioClient == null) {
            log.info("MinIO未启用，使用本地文件存储");
            return;
        }

        try {
            String bucketName = minioConfig.getBucketName();
            boolean exists = minioClient.bucketExists(
                    BucketExistsArgs.builder().bucket(bucketName).build()
            );

            if (!exists) {
                minioClient.makeBucket(
                        MakeBucketArgs.builder().bucket(bucketName).build()
                );
                log.info("创建MinIO存储桶成功: {}", bucketName);
                
                // 设置存储桶策略为公开读取
                String policy = """
                    {
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Effect": "Allow",
                                "Principal": {"AWS": ["*"]},
                                "Action": ["s3:GetObject"],
                                "Resource": ["arn:aws:s3:::%s/*"]
                            }
                        ]
                    }
                    """.formatted(bucketName);
                
                minioClient.setBucketPolicy(
                        SetBucketPolicyArgs.builder()
                                .bucket(bucketName)
                                .config(policy)
                                .build()
                );
                log.info("设置存储桶公开读取策略成功");
            } else {
                log.info("MinIO存储桶已存在: {}", bucketName);
            }
        } catch (Exception e) {
            log.error("初始化MinIO存储桶失败", e);
        }
    }

    @Override
    public String uploadFile(MultipartFile file, Long userId) {
        // 生成对象名：userId/yyyy/MM/dd/uuid.extension
        String dateDir = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy/MM/dd"));
        String originalFilename = file.getOriginalFilename();
        String extension = "";
        if (originalFilename != null && originalFilename.contains(".")) {
            extension = originalFilename.substring(originalFilename.lastIndexOf("."));
        }
        String objectName = String.format("%d/%s/%s%s", userId, dateDir, UUID.randomUUID(), extension);
        
        return uploadFile(file, objectName);
    }

    @Override
    public String uploadFile(MultipartFile file, String objectName) {
        if (!isEnabled()) {
            throw new RuntimeException("MinIO未启用");
        }

        try {
            String contentType = file.getContentType();
            if (contentType == null) {
                contentType = "application/octet-stream";
            }

            minioClient.putObject(
                    PutObjectArgs.builder()
                            .bucket(minioConfig.getBucketName())
                            .object(objectName)
                            .stream(file.getInputStream(), file.getSize(), -1)
                            .contentType(contentType)
                            .build()
            );

            log.info("文件上传到MinIO成功: bucket={}, object={}", minioConfig.getBucketName(), objectName);
            
            // 返回对象名（相对路径），由getFileUrl方法构建完整URL
            return objectName;
        } catch (Exception e) {
            log.error("上传文件到MinIO失败: {}", objectName, e);
            throw new RuntimeException("文件上传失败: " + e.getMessage());
        }
    }

    @Override
    public String getFileUrl(String objectName) {
        if (!isEnabled() || objectName == null || objectName.isEmpty()) {
            return "";
        }

        // 直接返回公开访问URL
        // 格式: http://endpoint/bucket/objectName
        String endpoint = minioConfig.getEndpoint();
        String bucketName = minioConfig.getBucketName();
        
        // 确保endpoint没有尾部斜杠
        if (endpoint.endsWith("/")) {
            endpoint = endpoint.substring(0, endpoint.length() - 1);
        }
        
        return String.format("%s/%s/%s", endpoint, bucketName, objectName);
    }

    @Override
    public void deleteFile(String objectName) {
        if (!isEnabled()) {
            return;
        }

        try {
            minioClient.removeObject(
                    RemoveObjectArgs.builder()
                            .bucket(minioConfig.getBucketName())
                            .object(objectName)
                            .build()
            );
            log.info("从MinIO删除文件成功: {}", objectName);
        } catch (Exception e) {
            log.error("从MinIO删除文件失败: {}", objectName, e);
        }
    }

    @Override
    public boolean fileExists(String objectName) {
        if (!isEnabled()) {
            return false;
        }

        try {
            minioClient.statObject(
                    StatObjectArgs.builder()
                            .bucket(minioConfig.getBucketName())
                            .object(objectName)
                            .build()
            );
            return true;
        } catch (ErrorResponseException e) {
            if (e.errorResponse().code().equals("NoSuchKey")) {
                return false;
            }
            throw new RuntimeException("检查文件是否存在失败", e);
        } catch (Exception e) {
            throw new RuntimeException("检查文件是否存在失败", e);
        }
    }

    @Override
    public InputStream getFileStream(String objectName) {
        if (!isEnabled()) {
            return null;
        }

        try {
            return minioClient.getObject(
                    GetObjectArgs.builder()
                            .bucket(minioConfig.getBucketName())
                            .object(objectName)
                            .build()
            );
        } catch (Exception e) {
            log.error("获取文件流失败: {}", objectName, e);
            throw new RuntimeException("获取文件流失败", e);
        }
    }

    @Override
    public boolean isEnabled() {
        return minioConfig.isEnabled() && minioClient != null;
    }
}
