package com.dogidentification.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("registrations")
public class Registration {
    @TableId(type = IdType.AUTO)
    private Long id;
    
    private Long dogId;
    private String registrationType;  // IMAGE, VIDEO, MULTI_IMAGE
    private String vectorType;  // FRONT(正面照), SIDE(侧面照), NOSE(鼻纹照), BODY(全身照-历史)
    private String filePath;
    private String fileType;
    private Long fileSize;
    private Integer frameCount;
    private String vectorId;  // Milvus向量ID
    private Integer featureDim;
    private String status;  // PENDING, PROCESSING, SUCCESS, FAILED
    private Integer processingTime;
    private String errorMessage;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    @TableLogic(value = "0", delval = "1")
    private Boolean deleted = false;
}

