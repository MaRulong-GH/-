package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.dogidentification.common.Result;
import com.dogidentification.entity.CatBreed;
import com.dogidentification.mapper.CatBreedMapper;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "宠物猫品种（公开）", description = "供 App / 前端下拉选择使用")
@RestController
@RequestMapping("/cat-breeds")
@RequiredArgsConstructor
public class CatBreedController {

    private final CatBreedMapper catBreedMapper;

    @Operation(summary = "搜索猫品种列表（关键字匹配名称或别名）")
    @GetMapping("/search")
    public Result<List<CatBreed>> search(
            @RequestParam(defaultValue = "") String keyword,
            @RequestParam(defaultValue = "50") Integer limit
    ) {
        LambdaQueryWrapper<CatBreed> wrapper = new LambdaQueryWrapper<>();
        if (StringUtils.hasText(keyword)) {
            wrapper.like(CatBreed::getName, keyword)
                   .or()
                   .like(CatBreed::getAlias, keyword);
        }
        wrapper.orderByAsc(CatBreed::getName);
        wrapper.last("LIMIT " + Math.min(limit, 200));
        List<CatBreed> list = catBreedMapper.selectList(wrapper);
        return Result.success(list);
    }
}
