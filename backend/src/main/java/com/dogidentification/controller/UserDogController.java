package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.dto.MyDogResponse;
import com.dogidentification.dto.DogUpdateRequest;
import com.dogidentification.entity.Dog;
import com.dogidentification.entity.Registration;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.DogMapper;
import com.dogidentification.mapper.RegistrationMapper;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.FileUrlService;
import com.dogidentification.service.PetDeletionService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.stream.Collectors;

@Tag(name = "用户-我的犬只", description = "用户犬只列表与管理")
@RestController
@RequestMapping("/user/dogs")
@RequiredArgsConstructor
public class UserDogController {

    private final DogMapper dogMapper;
    private final RegistrationMapper registrationMapper;
    private final UserMapper userMapper;
    private final FileUrlService fileUrlService;
    private final PetDeletionService petDeletionService;

    @Operation(summary = "获取我的犬只列表（分页）")
    @GetMapping
    public Result<Page<MyDogResponse>> listMyDogs(
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }

        Page<Dog> dogPage = new Page<>(page, size);
        Page<Dog> resultPage = dogMapper.selectPage(dogPage, new LambdaQueryWrapper<Dog>()
                .eq(Dog::getUserId, userId)
                .orderByDesc(Dog::getCreatedAt));

        List<MyDogResponse> resp = new ArrayList<>();
        for (Dog d : resultPage.getRecords()) {
            MyDogResponse item = new MyDogResponse();
            item.setId(d.getId());
            item.setName(d.getName());
            item.setBreed(d.getBreed());
            item.setColor(d.getColor());
            item.setGender(d.getGender());
            item.setBirthDate(d.getBirthDate());
            item.setDescription(d.getDescription());
            item.setLatitude(d.getLatitude());
            item.setLongitude(d.getLongitude());
            item.setAddress(d.getAddress());
            item.setStatus(d.getStatus());
            item.setRegistrationType(d.getRegistrationType());
            item.setCreatedAt(d.getCreatedAt());
            item.setUpdatedAt(d.getUpdatedAt());

            List<Registration> allRegs = registrationMapper.selectAllByDogId(d.getId());
            if (!allRegs.isEmpty()) {
                item.setImagePath(fileUrlService.getFileUrl(allRegs.get(0).getFilePath()));
                List<String> paths = allRegs.stream()
                        .map(Registration::getFilePath)
                        .filter(Objects::nonNull)
                        .map(fileUrlService::getFileUrl)
                        .collect(Collectors.toList());
                item.setImagePaths(paths);
            }

            resp.add(item);
        }
        Page<MyDogResponse> respPage = new Page<>(resultPage.getCurrent(), resultPage.getSize(), resultPage.getTotal());
        respPage.setRecords(resp);
        return Result.success(respPage);
    }

    @Operation(summary = "删除我的犬只")
    @DeleteMapping("/{dogId}")
    public Result<?> deleteMyDog(@PathVariable("dogId") Long dogId) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        Dog dog = dogMapper.selectById(dogId);
        if (dog == null) {
            return Result.error(404, "犬只不存在");
        }
        if (!userId.equals(dog.getUserId())) {
            return Result.error(403, "无权限操作");
        }
        try {
            petDeletionService.deleteDog(dogId);
            return Result.success("删除成功", null);
        } catch (Exception e) {
            return Result.error(500, "删除失败，向量数据未能完成清理: " + e.getMessage());
        }
    }

    @Operation(summary = "编辑我的犬只（仅修改信息，不修改照片特征）")
    @PutMapping("/{dogId}")
    public Result<MyDogResponse> updateMyDog(
            @PathVariable("dogId") Long dogId,
            @RequestBody DogUpdateRequest request
    ) {
        Long userId = getCurrentUserId();
        if (userId == null) {
            return Result.error(401, "未登录");
        }
        Dog dog = dogMapper.selectById(dogId);
        if (dog == null) {
            return Result.error(404, "犬只不存在");
        }
        if (!userId.equals(dog.getUserId())) {
            return Result.error(403, "无权限操作");
        }

        if (request.getName() != null && !request.getName().isBlank()) dog.setName(request.getName().trim());
        if (request.getBreed() != null && !request.getBreed().isBlank()) dog.setBreed(request.getBreed().trim());
        if (request.getColor() != null && !request.getColor().isBlank()) dog.setColor(request.getColor().trim());
        if (request.getGender() != null && !request.getGender().isBlank()) dog.setGender(request.getGender().trim());
        if (request.getBirthDate() != null) {
            String birthDate = request.getBirthDate().trim();
            dog.setBirthDate(!birthDate.isEmpty() ? LocalDate.parse(birthDate) : null);
        }
        if (request.getDescription() != null) dog.setDescription(request.getDescription());

        if (request.getLatitude() != null) dog.setLatitude(request.getLatitude());
        if (request.getLongitude() != null) dog.setLongitude(request.getLongitude());
        if (request.getAddress() != null) dog.setAddress(request.getAddress());
        if (request.getStatus() != null && !request.getStatus().isBlank()) dog.setStatus(request.getStatus().trim());

        dog.setUpdatedAt(LocalDateTime.now());
        dogMapper.updateById(dog);

        MyDogResponse resp = new MyDogResponse();
        resp.setId(dog.getId());
        resp.setName(dog.getName());
        resp.setBreed(dog.getBreed());
        resp.setColor(dog.getColor());
        resp.setGender(dog.getGender());
        resp.setBirthDate(dog.getBirthDate());
        resp.setDescription(dog.getDescription());
        resp.setLatitude(dog.getLatitude());
        resp.setLongitude(dog.getLongitude());
        resp.setAddress(dog.getAddress());
        resp.setStatus(dog.getStatus());
        resp.setRegistrationType(dog.getRegistrationType());
        resp.setCreatedAt(dog.getCreatedAt());
        resp.setUpdatedAt(dog.getUpdatedAt());

        List<Registration> allRegs = registrationMapper.selectAllByDogId(dog.getId());
        if (!allRegs.isEmpty()) {
            resp.setImagePath(fileUrlService.getFileUrl(allRegs.get(0).getFilePath()));
            List<String> paths = allRegs.stream()
                    .map(Registration::getFilePath)
                    .filter(Objects::nonNull)
                    .map(fileUrlService::getFileUrl)
                    .collect(Collectors.toList());
            resp.setImagePaths(paths);
        }
        return Result.success("更新成功", resp);
    }

    private Long getCurrentUserId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !authentication.isAuthenticated()) {
            return null;
        }
        String username = authentication.getName();
        if (username == null) {
            return null;
        }
        User user = userMapper.selectByUsername(username);
        return user != null ? user.getId() : null;
    }
}

