package com.dogidentification.controller;

import com.dogidentification.common.Result;
import com.dogidentification.service.AiService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;
import java.util.Map;

@Tag(name = "AI测试", description = "AI服务测试接口")
@RestController
@RequestMapping("/admin/ai/test")
@RequiredArgsConstructor
public class AiTestController {

    private final AiService aiService;

    @Operation(summary = "测试特征提取", description = "上传图片测试特征提取功能")
    @PostMapping("/extract")
    public Result<?> testExtract(@RequestParam("file") MultipartFile file) {
        try {
            if (file.isEmpty()) {
                return Result.error(400, "文件不能为空");
            }

            // 验证文件类型
            String contentType = file.getContentType();
            if (contentType == null || !contentType.startsWith("image/")) {
                return Result.error(400, "请上传图片文件");
            }

            // 调用AI服务提取特征
            List<Double> features = aiService.extractFeatures(file);

            return Result.success("特征提取成功", Map.of(
                    "dimension", features.size(),
                    "feature_sample", features.subList(0, Math.min(10, features.size())),
                    "file_size", file.getSize(),
                    "file_type", contentType
            ));
        } catch (Exception e) {
            return Result.error(500, "特征提取失败: " + e.getMessage());
        }
    }
}

