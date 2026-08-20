package com.dogidentification.controller;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.entity.DogBreed;
import com.dogidentification.service.DogBreedService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "宠物犬品种管理", description = "系统设置 - 宠物犬品种增删改查")
@RestController
@RequestMapping("/admin/dog-breeds")
@RequiredArgsConstructor
public class DogBreedAdminController {

    private final DogBreedService dogBreedService;

    @Operation(summary = "分页查询犬种")
    @GetMapping("/page")
    public Result<Page<DogBreed>> page(
            @RequestParam(defaultValue = "") String keyword,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size
    ) {
        Page<DogBreed> result = dogBreedService.pageBreeds(keyword, page, size);
        return Result.success(result);
    }

    @Operation(summary = "获取全部犬种（下拉选项用）")
    @GetMapping("/list")
    public Result<List<DogBreed>> listAll() {
        Page<DogBreed> page = dogBreedService.pageBreeds(null, 1, Integer.MAX_VALUE);
        return Result.success(page.getRecords());
    }

    @Operation(summary = "新增犬种")
    @PostMapping
    public Result<DogBreed> create(@RequestBody DogBreed breed) {
        DogBreed created = dogBreedService.create(breed);
        return Result.success(created);
    }

    @Operation(summary = "更新犬种")
    @PutMapping("/{id}")
    public Result<DogBreed> update(@PathVariable Long id, @RequestBody DogBreed breed) {
        DogBreed updated = dogBreedService.update(id, breed);
        return Result.success(updated);
    }

    @Operation(summary = "删除犬种")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        try {
            dogBreedService.delete(id);
            return Result.success();
        } catch (IllegalArgumentException e) {
            return Result.error(404, e.getMessage());
        }
    }
}

