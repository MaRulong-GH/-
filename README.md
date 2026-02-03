# 宠物犬识别服务系统

## 项目概述

一套完整的宠物犬识别服务系统，支持图片/视频注册、特征提取、向量检索等功能，实现走失犬只寻回、身份核验等业务场景。

## 系统架构

```
┌─────────────┐
│  Vue前端    │
│  (用户界面)  │
└──────┬──────┘
       │ HTTP/REST
┌──────▼─────────────────────────────────┐
│  Java后端服务 (Spring Boot)            │
│  - 用户管理                              │
│  - 后台管理                              │
│  - 业务逻辑                              │
│  - API网关                               │
└──────┬─────────────────────────────────┘
       │ HTTP/gRPC
┌──────▼─────────────────────────────────┐
│  Python AI服务 (FastAPI)                │
│  - 特征提取 (深度学习模型)                │
│  - 关键帧提取                            │
│  - 向量生成                              │
└──────┬─────────────────────────────────┘
       │
┌──────▼─────────────────────────────────┐
│  向量数据库 (Milvus)                    │
│  - 特征向量存储                          │
│  - 相似度检索                            │
└─────────────────────────────────────────┘
```

## 技术栈

### 后端服务 (Java)
- **框架**: Spring Boot 3+ ,springSecurity+JWT
-**JDk**:21
- **数据库**: MySQL 8.0+ (业务数据)
- **缓存**: Redis (会话、缓存)
- **消息队列**: RabbitMQ
- **ORM**: MyBatis-Plus
- **API文档**: Swagger

### AI服务 (Python)
- **框架**: FastAPI
- **深度学习**: PyTorch/TensorFlow
- **模型**: Vision Transformer
- **图像处理**: OpenCV, PIL
- **视频处理**: FFmpeg, OpenCV
- **向量计算**: NumPy, Faiss

### 向量数据库
- **主选**: Milvus (推荐，支持分布式)

### 前端 (Vue)
- **框架**: Vue 3 + TypeScript
- **UI组件**: Element Plus / Ant Design Vue
- **构建工具**: Vite
- **状态管理**: Pinia
- **HTTP客户端**: Axios

### 基础设施
- **容器化**: Docker + Docker Compose
- **反向代理**: Nginx
- **监控**: Prometheus + Grafana
- **日志**: ELK Stack

## 核心功能模块

### 1. 注册模块
- 图片上传（单张/多张）
- 视频上传（自动关键帧提取）
- 特征提取与融合
- 向量入库

### 2. 搜索模块
- 图片检索
- 相似度计算
- Top-K结果返回

### 3. 管理模块
- 用户管理
- 犬只档案管理
- 数据统计
- 系统配置

## 性能指标

| 指标项 | 目标值 | 说明 |
|--------|--------|------|
| 向量数据库容量 | ≥100万条 | 支持水平扩展 |
| 搜索准确率 | ≥90% | Top-10命中率 |
| 单图注册响应时间 | ≤2秒 | 单张图片特征提取+入库 |
| 多图注册响应时间 | ≤5秒 | 5-10张关键帧处理 |
| 视频注册响应时间 | ≤8秒 | 不含上传，视频≤30秒 |
| 搜索响应时间 | ≤1秒 | 端到端响应 |

## 项目结构

```
Identification/
├── backend/              # Java后端服务
│   ├── src/
│   ├── pom.xml
│   └── ...
├── ai-service/           # Python AI服务
│   ├── app/
│   ├── models/
│   ├── requirements.txt
│   └── ...
├── frontend/             # Vue前端
│   ├── src/
│   ├── package.json
│   └── ...
├── docker/               # Docker配置
├── docs/                 # 文档
└── scripts/              # 部署脚本
```

## 快速开始

### 环境要求
- JDK 21+
- Python 3.8+
- Node.js 16+
- Docker & Docker Compose
- MySQL 8.0+
- Redis
- Milvus

### 启动步骤

1. 启动基础设施
```bash
docker-compose up -d mysql redis milvus
```

2. 启动AI服务
```bash
cd ai-service
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

3. 启动Java后端
```bash
cd backend
mvn spring-boot:run
```

4. 启动前端
```bash
cd frontend
npm install
npm run dev
```

## 开发计划

- [x] 项目架构设计
- [ ] 后端基础框架搭建
- [ ] AI服务框架搭建
- [ ] 前端基础框架搭建
- [ ] 特征提取模型集成
- [ ] 向量数据库集成
- [ ] 关键帧提取实现
- [ ] 多帧特征融合
- [ ] API接口开发
- [ ] 性能优化
- [ ] 测试数据集准备
- [ ] 系统测试与调优

## 许可证

MIT License

