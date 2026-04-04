package com.dogidentification.service;

import com.dogidentification.common.Result;
import com.dogidentification.dto.DogRegistrationRequest;
import com.dogidentification.dto.RegistrationResponse;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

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
     * 为已有犬只追加一张图片（新建 Registration + 入向量库）
     */
    Result<RegistrationResponse> addImageToDog(Long dogId, DogRegistrationRequest request, Long userId);

    /**
     * 注册犬只（多图）：一只狗，多张照片，多条 registration
     */
    Result<RegistrationResponse> registerDogWithMultiImages(DogRegistrationRequest request, Long userId);

    /**
     * 注册犬只（多图）- 参数形式，供前端多图上传
     */
    Result<RegistrationResponse> registerDogWithMultiImages(String name, String breed, String color, String gender, String birthDate, String description, String status, Double latitude, Double longitude, String address, MultipartFile[] files, String[] vectorTypes, Long userId);
}

