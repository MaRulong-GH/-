package com.dogidentification.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("dog_breeds")
public class DogBreed {
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 品种名称（唯一） */
    private String name;

    /** 英文名 / 别名 */
    private String alias;

    /** 说明 */
    private String description;

    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    @TableLogic(value = "0", delval = "1")
    private Boolean deleted = false;
}

