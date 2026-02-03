# API接口文档

## 基础信息

- **Base URL**: `http://api.example.com/api/v1`
- **AI Service URL**: `http://ai.example.com/ai/v1`
- **认证方式**: JWT Token
- **数据格式**: JSON (multipart/form-data for file upload)

## 认证

所有需要认证的接口，需要在Header中携带Token:
```
Authorization: Bearer {token}
```

## 一、用户认证接口

### 1.1 用户注册
```
POST /auth/register
```

**请求参数**:
```json
{
    "username": "string (必填, 3-20字符)",
    "password": "string (必填, 6-20字符)",
    "email": "string (可选, 邮箱格式)",
    "phone": "string (可选, 11位手机号)"
}
```

**响应示例**:
```json
{
    "code": 200,
    "message": "注册成功",
    "data": {
        "userId": 1,
        "username": "testuser",
        "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    }
}
```

### 1.2 用户登录
```
POST /auth/login
```

**请求参数**:
```json
{
    "username": "string (必填)",
    "password": "string (必填)"
}
```

**响应示例**:
```json
{
    "code": 200,
    "message": "登录成功",
    "data": {
        "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "userInfo": {
            "userId": 1,
            "username": "testuser",
            "email": "test@example.com",
            "role": "USER"
        }
    }
}
```

## 二、犬只管理接口

### 2.1 创建犬只档案
```
POST /dogs
```

**请求参数**:
```json
{
    "name": "string (必填, 犬只名称)",
    "breed": "string (可选, 品种)",
    "color": "string (可选, 毛色)",
    "gender": "string (可选, MALE/FEMALE/UNKNOWN)",
    "birthDate": "string (可选, YYYY-MM-DD)",
    "description": "string (可选, 描述)"
}
```

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "dogId": 1,
        "name": "旺财",
        "breed": "金毛",
        "status": "ACTIVE",
        "createdAt": "2024-01-01 10:00:00"
    }
}
```

### 2.2 获取犬只列表
```
GET /dogs?page=1&size=10&status=ACTIVE
```

**查询参数**:
- `page`: 页码，默认1
- `size`: 每页数量，默认10
- `status`: 状态筛选，ACTIVE/LOST/FOUND

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "total": 100,
        "page": 1,
        "size": 10,
        "list": [
            {
                "dogId": 1,
                "name": "旺财",
                "breed": "金毛",
                "status": "ACTIVE",
                "createdAt": "2024-01-01 10:00:00"
            }
        ]
    }
}
```

### 2.3 获取犬只详情
```
GET /dogs/{dogId}
```

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "dogId": 1,
        "name": "旺财",
        "breed": "金毛",
        "color": "金色",
        "gender": "MALE",
        "birthDate": "2020-01-01",
        "description": "温顺可爱",
        "status": "ACTIVE",
        "registrations": [
            {
                "registrationId": 1,
                "type": "IMAGE",
                "createdAt": "2024-01-01 10:00:00"
            }
        ]
    }
}
```

## 三、注册接口

### 3.1 图片注册
```
POST /dogs/register/image
Content-Type: multipart/form-data
```

**请求参数**:
- `dogId`: int (必填, 犬只ID)
- `file`: File (必填, 图片文件, 支持jpg/png, 最大10MB)

**响应示例**:
```json
{
    "code": 200,
    "message": "注册成功",
    "data": {
        "registrationId": 1,
        "vectorId": "milvus_vector_id",
        "processingTime": 1500,
        "status": "SUCCESS"
    }
}
```

### 3.2 视频注册
```
POST /dogs/register/video
Content-Type: multipart/form-data
```

**请求参数**:
- `dogId`: int (必填, 犬只ID)
- `file`: File (必填, 视频文件, 支持mp4/avi, 最大100MB, 时长≤30秒)
- `frameCount`: int (可选, 提取帧数, 默认10, 范围5-10)

**响应示例**:
```json
{
    "code": 200,
    "message": "注册成功",
    "data": {
        "registrationId": 1,
        "vectorId": "milvus_vector_id",
        "frameCount": 8,
        "processingTime": 6500,
        "status": "SUCCESS"
    }
}
```

### 3.3 多图注册
```
POST /dogs/register/multi-image
Content-Type: multipart/form-data
```

**请求参数**:
- `dogId`: int (必填, 犬只ID)
- `files`: File[] (必填, 图片文件数组, 5-10张, 每张最大10MB)

**响应示例**:
```json
{
    "code": 200,
    "message": "注册成功",
    "data": {
        "registrationId": 1,
        "vectorId": "milvus_vector_id",
        "imageCount": 5,
        "processingTime": 4200,
        "status": "SUCCESS"
    }
}
```

### 3.4 查询注册状态
```
GET /registrations/{registrationId}
```

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "registrationId": 1,
        "dogId": 1,
        "type": "IMAGE",
        "status": "SUCCESS",
        "processingTime": 1500,
        "createdAt": "2024-01-01 10:00:00"
    }
}
```

## 四、搜索接口

### 4.1 图片搜索
```
POST /search/image
Content-Type: multipart/form-data
```

**请求参数**:
- `file`: File (必填, 图片文件, 支持jpg/png, 最大10MB)
- `topK`: int (可选, 返回结果数, 默认10, 范围1-50)

**响应示例**:
```json
{
    "code": 200,
    "message": "搜索成功",
    "data": {
        "results": [
            {
                "dogId": 1,
                "dogName": "旺财",
                "breed": "金毛",
                "registrationId": 1,
                "similarity": 0.95,
                "imageUrl": "http://..."
            },
            {
                "dogId": 2,
                "dogName": "小白",
                "breed": "比熊",
                "registrationId": 2,
                "similarity": 0.87,
                "imageUrl": "http://..."
            }
        ],
        "searchTime": 850,
        "total": 2
    }
}
```

### 4.2 搜索历史
```
GET /search/history?page=1&size=10
```

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "total": 50,
        "page": 1,
        "size": 10,
        "list": [
            {
                "searchId": 1,
                "queryImageUrl": "http://...",
                "resultCount": 5,
                "searchTime": 850,
                "createdAt": "2024-01-01 10:00:00"
            }
        ]
    }
}
```

## 五、AI服务接口

### 5.1 特征提取
```
POST /ai/v1/features/extract
Content-Type: multipart/form-data
```

**请求参数**:
- `file`: File (必填, 图片文件)
- `type`: string (可选, image/video, 默认image)

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "features": [0.1, 0.2, 0.3, ...],  // 512维向量
        "dim": 512
    }
}
```

### 5.2 关键帧提取
```
POST /ai/v1/video/keyframes
Content-Type: multipart/form-data
```

**请求参数**:
- `file`: File (必填, 视频文件)
- `count`: int (可选, 提取帧数, 默认10)

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "keyframes": [
            {
                "frameIndex": 10,
                "timestamp": 1.0,
                "imagePath": "/tmp/frame_10.jpg",
                "quality": 0.85
            },
            {
                "frameIndex": 25,
                "timestamp": 2.5,
                "imagePath": "/tmp/frame_25.jpg",
                "quality": 0.92
            }
        ],
        "totalFrames": 100,
        "extractedCount": 8
    }
}
```

### 5.3 多帧特征融合
```
POST /ai/v1/features/fuse
Content-Type: application/json
```

**请求参数**:
```json
{
    "features": [
        [0.1, 0.2, ...],  // 第一帧特征
        [0.2, 0.3, ...],  // 第二帧特征
        ...
    ],
    "method": "average"  // average/attention/max
}
```

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "fusedFeatures": [0.15, 0.25, ...],  // 融合后的特征
        "dim": 512,
        "method": "average"
    }
}
```

## 六、管理后台接口

### 6.1 数据统计
```
GET /admin/statistics
```

**响应示例**:
```json
{
    "code": 200,
    "data": {
        "totalUsers": 1000,
        "totalDogs": 5000,
        "totalRegistrations": 10000,
        "totalSearches": 50000,
        "todayRegistrations": 100,
        "todaySearches": 500
    }
}
```

### 6.2 系统配置
```
GET /admin/config
PUT /admin/config
```

## 七、错误码说明

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权，需要登录 |
| 403 | 无权限访问 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
| 1001 | 用户名已存在 |
| 1002 | 用户名或密码错误 |
| 1003 | Token已过期 |
| 2001 | 犬只不存在 |
| 2002 | 文件格式不支持 |
| 2003 | 文件大小超限 |
| 3001 | 特征提取失败 |
| 3002 | 向量检索失败 |
| 3003 | 关键帧提取失败 |

## 八、响应格式规范

### 成功响应
```json
{
    "code": 200,
    "message": "操作成功",
    "data": {...}
}
```

### 错误响应
```json
{
    "code": 400,
    "message": "请求参数错误",
    "error": "详细错误信息",
    "timestamp": "2024-01-01T10:00:00Z"
}
```

