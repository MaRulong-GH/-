package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.dogidentification.common.Result;
import com.dogidentification.entity.DogBreed;
import com.dogidentification.mapper.DogBreedMapper;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "宠物犬品种（公开）", description = "供 App / 前端下拉选择使用")
@RestController
@RequestMapping("/dog-breeds")
@RequiredArgsConstructor
public class DogBreedController {

    private final DogBreedMapper dogBreedMapper;

    @Operation(summary = "搜索品种列表（关键字匹配名称或别名）")
    @GetMapping("/search")
    public Result<List<DogBreed>> search(
            @RequestParam(defaultValue = "") String keyword,
            @RequestParam(defaultValue = "50") Integer limit
    ) {
        LambdaQueryWrapper<DogBreed> wrapper = new LambdaQueryWrapper<>();
        if (StringUtils.hasText(keyword)) {
            wrapper.like(DogBreed::getName, keyword)
                   .or()
                   .like(DogBreed::getAlias, keyword);
        }
        wrapper.orderByAsc(DogBreed::getName);
        wrapper.last("LIMIT " + Math.min(limit, 200));
        List<DogBreed> list = dogBreedMapper.selectList(wrapper);
        return Result.success(list);
    }
}
