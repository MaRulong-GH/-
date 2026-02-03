package com.dogidentification.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import java.nio.file.Paths;

/**
 * 静态资源配置：对外暴露上传文件访问路径
 */
@Configuration
public class WebMvcConfig implements WebMvcConfigurer {

    /**
     * 文件上传根目录，来自配置：file.upload.path
     */
    @Value("${file.upload.path:/data/uploads}")
    private String uploadPath;

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        // 将物理路径映射为 /uploads/** 访问
        // 注意：应用有 context-path=/api/v1，因此最终访问路径为 /api/v1/uploads/**
        String location = Paths.get(uploadPath).toUri().toString();
        
        // 确保路径以 / 结尾，Spring 要求这样
        if (!location.endsWith("/")) {
            location += "/";
        }

        registry.addResourceHandler("/uploads/**")
                .addResourceLocations(location);
        
        // 打印调试信息
        System.out.println("静态资源映射配置:");
        System.out.println("  访问路径: /api/v1/uploads/**");
        System.out.println("  物理路径: " + location);
        System.out.println("  配置路径: " + uploadPath);
    }
}

