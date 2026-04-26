package com.dogidentification.service;

import com.dogidentification.common.Result;
import com.dogidentification.dto.CatRegistrationRequest;
import com.dogidentification.dto.CatRegistrationResponse;
import org.springframework.web.multipart.MultipartFile;

public interface CatRegistrationService {

    Result<CatRegistrationResponse> registerCat(CatRegistrationRequest request, Long userId);

    Result<CatRegistrationResponse> addImageToCat(Long catId, CatRegistrationRequest request, Long userId);

    Result<CatRegistrationResponse> registerCatWithVideo(CatRegistrationRequest request, Long userId);

    Result<CatRegistrationResponse> registerCatWithMultiImages(CatRegistrationRequest request, Long userId);

    Result<CatRegistrationResponse> registerCatWithMultiImages(
            String name,
            String breed,
            String color,
            String gender,
            String birthDate,
            String description,
            String status,
            Double latitude,
            Double longitude,
            String address,
            MultipartFile[] files,
            String[] vectorTypes,
            Long userId
    );
}
