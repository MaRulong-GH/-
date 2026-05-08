package com.dogidentification.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.MediaType;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authentication.AnonymousAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.web.access.AccessDeniedHandler;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * JWT 无效/过期时，过滤器未建立真实登录态，Spring 仍可能把请求视为「匿名已认证」，
 * 命中 {@code authenticated()} 后走 {@link AccessDeniedException}，默认响应为 HTTP 403。
 * 此处将「匿名用户访问需登录接口」规范为 HTTP 401 + 业务码 401，便于前端统一按 token 过期处理。
 */
@Component
public class RestAnonymousAccessDeniedHandler implements AccessDeniedHandler {

    private static final ObjectMapper MAPPER = new ObjectMapper();

    @Override
    public void handle(
            HttpServletRequest request,
            HttpServletResponse response,
            AccessDeniedException accessDeniedException
    ) throws IOException {
        Authentication auth = org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
        // 注意：AnonymousAuthenticationToken 的 isAuthenticated() 在 Spring 中为 true
        boolean anonymous = auth == null || auth instanceof AnonymousAuthenticationToken;

        response.setCharacterEncoding("UTF-8");
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);

        if (anonymous) {
            response.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
            Map<String, Object> body401 = new LinkedHashMap<>();
            body401.put("code", 401);
            body401.put("message", "未登录或登录已过期，请重新登录");
            body401.put("data", null);
            response.getWriter().write(MAPPER.writeValueAsString(body401));
            return;
        }

        response.setStatus(HttpServletResponse.SC_FORBIDDEN);
        Map<String, Object> body403 = new LinkedHashMap<>();
        body403.put("code", 403);
        body403.put("message", "无权限访问该资源");
        body403.put("data", null);
        response.getWriter().write(MAPPER.writeValueAsString(body403));
    }
}
