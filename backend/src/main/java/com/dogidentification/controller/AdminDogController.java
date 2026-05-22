package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.dto.AdminDogResponse;
import com.dogidentification.entity.Dog;
import com.dogidentification.entity.Registration;
import com.dogidentification.entity.User;
import com.dogidentification.mapper.DogMapper;
import com.dogidentification.mapper.RegistrationMapper;
import com.dogidentification.mapper.UserMapper;
import com.dogidentification.service.FileUrlService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;

@Tag(name = "犬只管理", description = "管理员后台犬只管理接口")
@RestController
@RequestMapping("/admin/dogs")
@RequiredArgsConstructor
public class AdminDogController {

    private final DogMapper dogMapper;
    private final UserMapper userMapper;
    private final RegistrationMapper registrationMapper;
    private final FileUrlService fileUrlService;

    @Operation(summary = "分页查询犬只列表")
    @GetMapping
    public Result<Page<AdminDogResponse>> getDogList(
            @RequestParam(required = false) String name,
            @RequestParam(required = false) String ownerUsername,
            @RequestParam(required = false) String status,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer size
    ) {
        Page<Dog> dogPage = new Page<>(page, size);

        LambdaQueryWrapper<Dog> wrapper = new LambdaQueryWrapper<>();

        if (StringUtils.hasText(name)) {
            wrapper.like(Dog::getName, name);
        }
        if (StringUtils.hasText(status)) {
            wrapper.eq(Dog::getStatus, status);
        }

        // 根据主人用户名筛选
        if (StringUtils.hasText(ownerUsername)) {
            List<User> users = userMapper.selectList(
                    new LambdaQueryWrapper<User>()
                            .like(User::getUsername, ownerUsername)
            );
            if (users.isEmpty()) {
                Page<AdminDogResponse> empty = new Page<>(page, size, 0);
                empty.setRecords(List.of());
                return Result.success(empty);
            }
            Set<Long> userIds = users.stream().map(User::getId).collect(Collectors.toSet());
            wrapper.in(Dog::getUserId, userIds);
        }

        wrapper.orderByDesc(Dog::getCreatedAt);

        Page<Dog> pageResult = dogMapper.selectPage(dogPage, wrapper);

        if (pageResult.getRecords().isEmpty()) {
            Page<AdminDogResponse> empty = new Page<>(pageResult.getCurrent(), pageResult.getSize(), 0);
            empty.setRecords(List.of());
            return Result.success(empty);
        }

        // 批量查询用户信息
        Set<Long> ownerIds = pageResult.getRecords().stream()
                .map(Dog::getUserId)
                .collect(Collectors.toSet());
        List<User> owners = userMapper.selectBatchIds(ownerIds);
        Map<Long, User> ownerMap = owners.stream()
                .collect(Collectors.toMap(User::getId, Function.identity()));

        // 构造返回 Page
        Page<AdminDogResponse> respPage = new Page<>(
                pageResult.getCurrent(),
                pageResult.getSize(),
                pageResult.getTotal()
        );

        List<AdminDogResponse> records = pageResult.getRecords().stream().map(dog -> {
            AdminDogResponse dto = new AdminDogResponse();
            dto.setId(dog.getId());
            dto.setName(dog.getName());
            dto.setBreed(dog.getBreed());
            dto.setColor(dog.getColor());
            dto.setGender(dog.getGender());
            dto.setBirthDate(dog.getBirthDate());
            dto.setLatitude(dog.getLatitude());
            dto.setLongitude(dog.getLongitude());
            dto.setAddress(dog.getAddress());
            dto.setStatus(dog.getStatus());
            dto.setCreatedAt(dog.getCreatedAt());
            dto.setUpdatedAt(dog.getUpdatedAt());

            User owner = ownerMap.get(dog.getUserId());
            if (owner != null) {
                dto.setOwnerId(owner.getId());
                dto.setOwnerUsername(owner.getUsername());
                dto.setOwnerPhone(owner.getPhone());
            }

            List<Registration> allRegs = registrationMapper.selectAllByDogId(dog.getId());
            if (!allRegs.isEmpty()) {
                List<String> paths = allRegs.stream()
                        .map(Registration::getFilePath)
                        .filter(Objects::nonNull)
                        .map(fileUrlService::getFileUrl)
                        .collect(Collectors.toList());
                dto.setImagePaths(paths);
                dto.setImagePath(paths.get(paths.size() - 1));
            }

            return dto;
        }).collect(Collectors.toList());

        respPage.setRecords(records);
        return Result.success(respPage);
    }
}

