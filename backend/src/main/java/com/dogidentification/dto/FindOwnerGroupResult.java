package com.dogidentification.dto;

import lombok.Data;
import java.util.List;

/**
 * 按主人分组的寻主搜索结果
 */
@Data
public class FindOwnerGroupResult {

    private Long ownerId;
    private String ownerName;
    private String ownerPhone;
    private String ownerEmail;
    private String ownerAddress;

    /** 该主人名下匹配到的犬只列表（已按相似度降序） */
    private List<DogItem> dogs;

    /** 该分组内最高相似度 */
    private Double maxSimilarity;

    @Data
    public static class DogItem {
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
    }
}
