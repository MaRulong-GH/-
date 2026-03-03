package com.dogidentification.controller;

import com.dogidentification.common.Result;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;

import java.util.Map;

@Tag(name = "地理编码", description = "地理编码代理接口")
@RestController
@RequestMapping("/geocode")
@RequiredArgsConstructor
public class GeocodeController {

    private final RestTemplate restTemplate;

    @Value("${tencent.map.key:DKVBZ-LAML7-ONBXX-H2Q2A-AVYI5-BZFIL}")
    private String qqMapKey;

    @Operation(summary = "逆地理编码", description = "根据经纬度获取详细地址信息")
    @GetMapping("/reverse")
    public Result<?> reverseGeocode(@RequestParam double lat, @RequestParam double lng) {
        String url = String.format(
                "https://apis.map.qq.com/ws/geocoder/v1/?location=%f,%f&key=%s&output=json",
                lat, lng, qqMapKey
        );

        try {
            @SuppressWarnings("unchecked")
            Map<String, Object> response = restTemplate.getForObject(url, Map.class);
            if (response != null && Integer.valueOf(0).equals(response.get("status"))) {
                return Result.success(response.get("result"));
            }
            String message = response != null ? String.valueOf(response.get("message")) : "请求失败";
            return Result.error(message);
        } catch (Exception e) {
            return Result.error("地理编码服务请求失败: " + e.getMessage());
        }
    }
}
