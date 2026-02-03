package com.dogidentification.service;

import com.dogidentification.common.Result;
import com.dogidentification.dto.DogRegistrationRequest;
import com.dogidentification.dto.RegistrationResponse;
import org.springframework.web.multipart.MultipartFile;

public interface RegistrationService {
    /**
     * 注册犬只（图片）
     */
    Result<RegistrationResponse> registerDog(DogRegistrationRequest request, Long userId);
    
    /**
     * 注册犬只（视频）
     */
    Result<RegistrationResponse> registerDogWithVideo(DogRegistrationRequest request, Long userId);
    
    /**
     * 注册犬只（多图）
     */
    Result<RegistrationResponse> registerDogWithMultiImages(DogRegistrationRequest request, Long userId);
}

