package com.dogidentification.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.dogidentification.entity.Cat;
import com.dogidentification.entity.CatRegistration;
import com.dogidentification.entity.Dog;
import com.dogidentification.entity.Registration;
import com.dogidentification.entity.SearchRecord;
import com.dogidentification.mapper.CatMapper;
import com.dogidentification.mapper.CatRegistrationMapper;
import com.dogidentification.mapper.DogMapper;
import com.dogidentification.mapper.RegistrationMapper;
import com.dogidentification.mapper.SearchRecordMapper;
import com.dogidentification.service.AiService;
import com.dogidentification.service.PetDeletionService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Slf4j
@Service
@RequiredArgsConstructor
public class PetDeletionServiceImpl implements PetDeletionService {

    private final DogMapper dogMapper;
    private final RegistrationMapper registrationMapper;
    private final CatMapper catMapper;
    private final CatRegistrationMapper catRegistrationMapper;
    private final SearchRecordMapper searchRecordMapper;
    private final AiService aiService;

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteDog(Long dogId) {
        Dog dog = dogMapper.selectById(dogId);
        if (dog == null) {
            throw new IllegalArgumentException("犬只不存在或已删除");
        }

        deleteDogData(dogId);
        log.info("犬只删除完成: dogId={}", dogId);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteCat(Long catId) {
        Cat cat = catMapper.selectById(catId);
        if (cat == null) {
            throw new IllegalArgumentException("猫只不存在或已删除");
        }

        deleteCatData(catId);
        log.info("猫只删除完成: catId={}", catId);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deletePetsByUserId(Long userId) {
        List<Dog> dogs = dogMapper.selectList(
                new LambdaQueryWrapper<Dog>().eq(Dog::getUserId, userId)
        );
        for (Dog dog : dogs) {
            deleteDogData(dog.getId());
        }

        List<Cat> cats = catMapper.selectList(
                new LambdaQueryWrapper<Cat>().eq(Cat::getUserId, userId)
        );
        for (Cat cat : cats) {
            deleteCatData(cat.getId());
        }

        searchRecordMapper.delete(
                new LambdaQueryWrapper<SearchRecord>().eq(SearchRecord::getUserId, userId)
        );
        log.info("用户关联宠物与搜索记录删除完成: userId={}, dogs={}, cats={}",
                userId, dogs.size(), cats.size());
    }

    private void deleteDogData(Long dogId) {
        // 先物理清理向量；失败时抛出异常，阻止业务数据被标记删除。
        aiService.deleteDogVectors(dogId);
        registrationMapper.delete(
                new LambdaQueryWrapper<Registration>().eq(Registration::getDogId, dogId)
        );
        dogMapper.deleteById(dogId);
    }

    private void deleteCatData(Long catId) {
        // 先物理清理向量；失败时抛出异常，阻止业务数据被标记删除。
        aiService.deleteCatVectors(catId);
        catRegistrationMapper.delete(
                new LambdaQueryWrapper<CatRegistration>().eq(CatRegistration::getCatId, catId)
        );
        catMapper.deleteById(catId);
    }
}
