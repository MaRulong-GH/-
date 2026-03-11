package com.dogidentification.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.dogidentification.common.Result;
import com.dogidentification.dto.MyDogResponse;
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
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.List;

@Tag(name = "用户-我的犬只", description = "用户犬只列表与管理")
@RestController
@RequestMapping("/user/dogs")
@RequiredArgsConstructor
public class UserDogController {

    private final DogMapper dogMapper;
    private final RegistrationMapper registrationMapper;
    private final UserMapper userMapper;
    private final FileUrlService fileUrlService;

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
            item.setCreatedAt(d.getCreatedAt());
            item.setUpdatedAt(d.getUpdatedAt());

            Registration latest = registrationMapper.selectLatestByDogId(d.getId());
            if (latest != null) {
                // 转换为完整URL
                item.setImagePath(fileUrlService.getFileUrl(latest.getFilePath()));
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
        dogMapper.deleteById(dogId);
        return Result.success("删除成功", null);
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

