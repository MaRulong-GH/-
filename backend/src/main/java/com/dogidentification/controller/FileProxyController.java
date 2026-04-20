package com.dogidentification.controller;

import com.dogidentification.config.MinioConfig;
import com.dogidentification.service.FileUrlService;
import com.dogidentification.service.MinioService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.FileSystemResource;
import org.springframework.core.io.InputStreamResource;
import org.springframework.core.io.Resource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.MediaTypeFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.HandlerMapping;

import jakarta.servlet.http.HttpServletRequest;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

/**
 * 文件代理控制器
 * 统一图片访问入口：手机/前端只需要访问 API 服务即可拿到 MinIO 或本地文件
 * 路径：GET /files/proxy/{objectName...}
 */
@Slf4j
@RestController
@RequestMapping("/files")
@RequiredArgsConstructor
public class FileProxyController {

    private final MinioService minioService;
    private final FileUrlService fileUrlService;
    private final MinioConfig minioConfig;

    @Value("${file.upload.path:/data/uploads}")
    private String uploadPath;

    /**
     * 文件代理接口
     * - MinIO 模式：从 MinIO 拉流并返回
     * - 本地模式：从本地磁盘读取并返回
     */
    @GetMapping("/proxy/**")
    public ResponseEntity<Resource> proxy(HttpServletRequest request) {
        // 取出 /files/proxy/ 之后的完整路径
        String fullPath = (String) request.getAttribute(HandlerMapping.PATH_WITHIN_HANDLER_MAPPING_ATTRIBUTE);
        String objectName = fullPath.replaceFirst("^/?files/proxy/?", "");
        if (objectName == null || objectName.isEmpty()) {
            return ResponseEntity.notFound().build();
        }

        try {
            objectName = java.net.URLDecoder.decode(objectName, "UTF-8");
        } catch (Exception ignored) {
        }

        log.debug("代理文件请求: {}", objectName);

        // 推断 Content-Type
        MediaType contentType = MediaTypeFactory.getMediaType(objectName)
                .orElse(MediaType.APPLICATION_OCTET_STREAM);

        try {
            if (fileUrlService.isMinioEnabled()) {
                InputStream stream = minioService.getFileStream(objectName);
                if (stream == null) {
                    return ResponseEntity.notFound().build();
                }
                Resource body = new InputStreamResource(stream);
                return ResponseEntity.ok()
                        .header(HttpHeaders.CACHE_CONTROL, "public, max-age=86400")
                        .contentType(contentType)
                        .body(body);
            } else {
                Path file = Paths.get(uploadPath).resolve(objectName).normalize();
                if (!file.startsWith(Paths.get(uploadPath).normalize())) {
                    return ResponseEntity.status(403).build();
                }
                if (!Files.exists(file)) {
                    return ResponseEntity.notFound().build();
                }
                Resource body = new FileSystemResource(file);
                return ResponseEntity.ok()
                        .header(HttpHeaders.CACHE_CONTROL, "public, max-age=86400")
                        .contentType(contentType)
                        .body(body);
            }
        } catch (Exception e) {
            log.error("代理文件失败: {}", objectName, e);
            return ResponseEntity.status(500).build();
        }
    }
}
