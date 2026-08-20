package com.dogidentification.entity;

import com.baomidou.mybatisplus.annotation.FieldStrategy;
import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableLogic;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Data
@TableName("cats")
public class Cat {
    @TableId(type = IdType.AUTO)
    private Long id;

    /**
     * 寻主流浪猫登记时可为 null；须配合 Flyway V17（user_id 列允许 NULL）。
     * insertStrategy=ALWAYS：否则 MP 默认忽略 null，INSERT 不含 user_id，MySQL 报 “无默认值”。
     */
    @TableField(insertStrategy = FieldStrategy.ALWAYS, updateStrategy = FieldStrategy.NOT_NULL)
    private Long userId;
    private String name;
    private String breed;
    private String color;
    private String gender;
    private LocalDate birthDate;
    private String description;
    private Double latitude;
    private Double longitude;
    private String address;
    private String status;
    private String registrationType;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    @TableLogic(value = "0", delval = "1")
    private Boolean deleted = false;
}
