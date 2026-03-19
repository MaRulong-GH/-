package com.dogidentification.service;

public interface SmsService {

    /**
     * 发送短信验证码或通知。
     * 实际项目中可对接阿里云、腾讯云等短信服务商。
     */
    void sendSms(String phone, String content);
}

