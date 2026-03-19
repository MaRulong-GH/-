package com.dogidentification.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.entity.DogBreed;

public interface DogBreedService {

    Page<DogBreed> pageBreeds(String keyword, int page, int size);

    DogBreed create(DogBreed breed);

    DogBreed update(Long id, DogBreed breed);

    void delete(Long id);
}

