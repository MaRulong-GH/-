# AI服务说明

## 快速开始

### 1. 环境准备

- Python 3.8+
- 虚拟环境（推荐）

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境（可选）

复制 `.env.example` 为 `.env` 并修改配置

### 4. 启动服务

```bash
# 方式1: 使用启动脚本
# Windows: start.bat
# Linux/Mac: bash start.sh

# 方式2: 直接启动
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 访问服务

- 服务地址: http://localhost:8000
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## 测试接口

### 测试特征提取

```bash
curl -X POST "http://localhost:8000/ai/v1/test/extract" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_image.jpg"
```

## 详细文档

请查看 `启动指南.md` 获取完整的启动说明和故障排除指南。

## 项目结构

```
ai-service/
├── app/
│   ├── api/              # API路由
│   │   ├── features.py   # 特征提取接口
│   │   ├── video.py      # 视频处理接口
│   │   └── test.py       # 测试接口
│   ├── core/             # 核心配置
│   │   └── config.py     # 配置管理
│   ├── services/         # 业务服务
│   │   ├── feature_extractor.py  # 特征提取器
│   │   ├── vector_service.py     # 向量服务
│   │   └── video_processor.py    # 视频处理器
│   └── main.py           # 应用入口
├── logs/                  # 日志目录
├── requirements.txt       # 依赖列表
├── .env.example          # 环境变量示例
├── start.bat             # Windows启动脚本
├── start.sh              # Linux/Mac启动脚本
└── 启动指南.md           # 详细启动指南
```
