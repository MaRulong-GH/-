package com.dogidentification.dto;

import lombok.Data;

@Data
public class UserQueryRequest {
    private String username;
    private String email;
    private Integer status;
    private Integer page = 1;
    private Integer size = 10;
}

