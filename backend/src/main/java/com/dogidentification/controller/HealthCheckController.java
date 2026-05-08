package com.dogidentification.controller;

import com.dogidentification.common.Result;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestTemplate;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 自检：后台进程 + AI 服务（FastAPI 根路径 GET /health）是否可达。
 * 完整 URL：{@code GET /api/v1/check/health}（取决于 context-path）
 */
@Slf4j
@Tag(name = "自检", description = "后台与 AI 服务健康检查")
@RestController
@RequestMapping("/check")
public class HealthCheckController {

    @Value("${ai.service.url:http://localhost:8000/ai/v1}")
    private String aiServiceUrl;

    @Value("${ai.health.connect-timeout-ms:2000}")
    private int aiHealthConnectMs;

    @Value("${ai.health.read-timeout-ms:3000}")
    private int aiHealthReadMs;

    @Operation(summary = "健康自检", description = "校验后台已启动并可访问 AI 服务的 /health")
    @GetMapping("/health")
    public ResponseEntity<Result<Map<String, String>>> health() {
        Map<String, String> data = new LinkedHashMap<>();
        data.put("backend", "后台正常启动");

        AiPing ok = pingAi();
        data.put("aiService", ok.ok ? "AI服务正常启动" : ok.message);

        if (ok.ok()) {
            return ResponseEntity.ok(Result.success("自检通过", data));
        }

        String msg = ok.message().isEmpty() ? "AI服务不可用" : ok.message();
        return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                .body(new Result<>(503, msg, data));
    }

    private record AiPing(boolean ok, String message) {}

    private AiPing pingAi() {
        String url = resolveAiHealthUrl();
        RestTemplate rt = createShortRestTemplate();
        try {
            ResponseEntity<String> resp = rt.exchange(url, HttpMethod.GET, null, String.class);
            if (resp.getStatusCode().is2xxSuccessful()) {
                return new AiPing(true, "");
            }
            return new AiPing(false, "AI服务返回非成功状态: " + resp.getStatusCode());
        } catch (RestClientException e) {
            log.warn("AI health 探测失败 URL={}: {}", url, e.getMessage());
            return new AiPing(false, "AI服务不可用或无法连接");
        }
    }

    private String resolveAiHealthUrl() {
        String base = aiServiceUrl == null ? "" : aiServiceUrl.trim().replaceAll("/+$", "");
        if (base.endsWith("/ai/v1")) {
            base = base.substring(0, base.length() - "/ai/v1".length());
        }
        if (base.isEmpty()) {
            base = "http://localhost:8000";
        }
        return base + "/health";
    }

    private RestTemplate createShortRestTemplate() {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(aiHealthConnectMs);
        factory.setReadTimeout(aiHealthReadMs);
        return new RestTemplate(factory);
    }
}
