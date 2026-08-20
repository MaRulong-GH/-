package com.dogidentification.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("cat_registrations")
public class CatRegistration {
    @TableId(type = IdType.AUTO)
    private Long id;

    private Long catId;
    private String registrationType;
    private String vectorType;
    private String filePath;
    private String fileType;
    private Long fileSize;
    private Integer frameCount;
    private String vectorId;
    private Integer featureDim;
    private String status;
    private Integer processingTime;
    private String errorMessage;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    @TableLogic(value = "0", delval = "1")
    private Boolean deleted = false;
}
