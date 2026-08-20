package com.dogidentification.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.entity.DogBreed;
import com.dogidentification.mapper.DogBreedMapper;
import com.dogidentification.service.DogBreedService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

@Service
@RequiredArgsConstructor
public class DogBreedServiceImpl implements DogBreedService {

    private final DogBreedMapper dogBreedMapper;

    @Override
    public Page<DogBreed> pageBreeds(String keyword, int page, int size) {
        Page<DogBreed> p = new Page<>(page, size);
        LambdaQueryWrapper<DogBreed> wrapper = new LambdaQueryWrapper<>();
        if (StringUtils.hasText(keyword)) {
            wrapper.like(DogBreed::getName, keyword)
                   .or()
                   .like(DogBreed::getAlias, keyword);
        }
        wrapper.orderByAsc(DogBreed::getName);
        return dogBreedMapper.selectPage(p, wrapper);
    }

    @Override
    public DogBreed create(DogBreed breed) {
        breed.setId(null);
        dogBreedMapper.insert(breed);
        return breed;
    }

    @Override
    public DogBreed update(Long id, DogBreed breed) {
        breed.setId(id);
        dogBreedMapper.updateById(breed);
        return dogBreedMapper.selectById(id);
    }

    @Override
    public void delete(Long id) {
        if (dogBreedMapper.selectById(id) == null) {
            throw new IllegalArgumentException("犬种不存在或已删除");
        }
        dogBreedMapper.deleteById(id);
    }
}

