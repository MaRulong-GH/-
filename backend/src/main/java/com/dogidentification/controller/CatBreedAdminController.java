package com.dogidentification.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.entity.CatBreed;
import com.dogidentification.service.CatBreedService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "宠物猫品种管理", description = "系统设置 - 宠物猫品种增删改查")
@RestController
@RequestMapping("/admin/cat-breeds")
@RequiredArgsConstructor
public class CatBreedAdminController {

    private final CatBreedService catBreedService;

    @Operation(summary = "分页查询猫种")
    @GetMapping("/page")
    public Result<Page<CatBreed>> page(
            @RequestParam(defaultValue = "") String keyword,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size
    ) {
        Page<CatBreed> result = catBreedService.pageBreeds(keyword, page, size);
        return Result.success(result);
    }

    @Operation(summary = "获取全部猫种（下拉选项用）")
    @GetMapping("/list")
    public Result<List<CatBreed>> listAll() {
        Page<CatBreed> page = catBreedService.pageBreeds(null, 1, Integer.MAX_VALUE);
        return Result.success(page.getRecords());
    }

    @Operation(summary = "新增猫种")
    @PostMapping
    public Result<CatBreed> create(@RequestBody CatBreed breed) {
        CatBreed created = catBreedService.create(breed);
        return Result.success(created);
    }

    @Operation(summary = "更新猫种")
    @PutMapping("/{id}")
    public Result<CatBreed> update(@PathVariable Long id, @RequestBody CatBreed breed) {
        CatBreed updated = catBreedService.update(id, breed);
        return Result.success(updated);
    }

    @Operation(summary = "删除猫种")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        try {
            catBreedService.delete(id);
            return Result.success();
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        }
    }
}
