package com.dogidentification.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.entity.CatBreed;

public interface CatBreedService {

    Page<CatBreed> pageBreeds(String keyword, int page, int size);

    CatBreed create(CatBreed breed);

    CatBreed update(Long id, CatBreed breed);

    void delete(Long id);
}
