package com.dogidentification.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("search_records")
public class SearchRecord {
    @TableId(type = IdType.AUTO)
    private Long id;

    private Long userId;
    private String searchImagePath;
    private Integer resultCount;
    private Double topSimilarity;
    private Long matchedDogId;
    private String matchedDogName;
    private String matchedDogImage;
    private String matchedOwnerName;
    private Double latitude;
    private Double longitude;
    private String address;
    private String searchType;
    private String status;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    @TableLogic(value = "0", delval = "1")
    private Boolean deleted = false;
}
