package com.dogidentification.dto;

import lombok.Data;
import java.util.List;

/**
 * 寻找主人搜索结果 DTO
 */
@Data
public class FindOwnerResult {

    private Long dogId;
    private String dogName;
    private String breed;
    private String color;
    private String status;
    /** 匹配到的那条 Registration 的图片（兼容旧版） */
    private String dogImagePath;
    /** 该犬只所有注册图片 */
    private List<String> dogImagePaths;
    private Double similarity;
    private String dogAddress;

    private Long ownerId;
    private String ownerName;
    private String ownerPhone;
    private String ownerEmail;
    private String ownerAddress;
}

