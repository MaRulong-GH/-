package com.dogidentification.service.impl;

import com.dogidentification.service.SmsService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Service
@Slf4j
public class SmsServiceImpl implements SmsService {

    @Override
    public void sendSms(String phone, String content) {
        // 这里先简单打印日志，后续可接入真实短信服务商
        log.info("【模拟发送短信】phone={}, content={}", phone, content);
    }
}

