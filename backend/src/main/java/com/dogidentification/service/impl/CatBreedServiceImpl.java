package com.dogidentification.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.entity.CatBreed;
import com.dogidentification.mapper.CatBreedMapper;
import com.dogidentification.service.CatBreedService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

@Service
@RequiredArgsConstructor
public class CatBreedServiceImpl implements CatBreedService {

    private final CatBreedMapper catBreedMapper;

    @Override
    public Page<CatBreed> pageBreeds(String keyword, int page, int size) {
        Page<CatBreed> p = new Page<>(page, size);
        LambdaQueryWrapper<CatBreed> wrapper = new LambdaQueryWrapper<>();
        if (StringUtils.hasText(keyword)) {
            wrapper.like(CatBreed::getName, keyword)
                   .or()
                   .like(CatBreed::getAlias, keyword);
        }
        wrapper.orderByAsc(CatBreed::getName);
        return catBreedMapper.selectPage(p, wrapper);
    }

    @Override
    public CatBreed create(CatBreed breed) {
        breed.setId(null);
        catBreedMapper.insert(breed);
        return breed;
    }

    @Override
    public CatBreed update(Long id, CatBreed breed) {
        breed.setId(id);
        catBreedMapper.updateById(breed);
        return catBreedMapper.selectById(id);
    }

    @Override
    public void delete(Long id) {
        if (catBreedMapper.selectById(id) == null) {
            throw new IllegalArgumentException("猫种不存在或已删除");
        }
        catBreedMapper.deleteById(id);
    }
}
