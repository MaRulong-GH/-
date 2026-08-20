package com.dogidentification.service;

/**
 * 宠物删除编排：Milvus 向量物理删除，业务数据逻辑删除。
 */
public interface PetDeletionService {

    void deleteDog(Long dogId);

    void deleteCat(Long catId);

    void deletePetsByUserId(Long userId);
}
