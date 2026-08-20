# Ubuntu 22.04 生产测试部署方案

本文基于当前仓库代码整理，目标是在优云智算 Ubuntu 22.04 64 位服务器上部署 Web 前端、Spring Boot 后端、FastAPI AI 服务，以及 MySQL、Redis、RabbitMQ、MinIO、Milvus 等中间件，供生产测试使用。

## 1. 当前项目结构与部署对象

| 模块 | 路径 | 技术栈 | 部署形态 | 端口 |
| --- | --- | --- | --- | --- |
| Web 管理前端 | `frontend/` | Vue 3 + Vite + Element Plus | 构建静态文件，由 Nginx 托管 | 80/443 |
| 移动端/H5 | `app/` | uni-app + Vue 3 | H5 可构建静态文件；App 需 HBuilderX/云打包 | 生产通常走 80/443 |
| Java 后端 | `backend/` | Spring Boot 3.2 + Java 21 + MyBatis-Plus | `java -jar` 或容器 | 8080 |
| AI 服务 | `ai-service/` | FastAPI + PyTorch + Milvus SDK | systemd + Python venv，或 GPU 容器 | 8000 |
| 训练代码 | `training/` | PyTorch 训练脚本 | 不建议部署到生产测试服务，仅用于产出模型 | 无 |
| 原生检测插件 | `dog-detector/`、`cat-detector/` | Android + ONNX Runtime | App 打包依赖，不是服务器服务 | 无 |
| Docker 中间件 | `docker-compose.yml`、`docker/` | MySQL/Redis/Milvus/MinIO/RabbitMQ/Nginx | Docker Compose | 多端口 |

建议生产测试拓扑：

```text
Client / App
  -> Nginx 80/443
      -> /api/  -> backend:8080/api/v1
      -> /ai/   -> ai-service:8000/ai/v1
      -> /      -> frontend/dist

backend
  -> MySQL
  -> Redis
  -> RabbitMQ
  -> MinIO
  -> ai-service

ai-service
  -> GPU + 本地模型文件
  -> Milvus
```

## 2. 推荐服务器规格

AI 服务当前以推理为主，模型包含犬主模型、犬鼻纹模型、猫主模型，并可加载 YOLOv8 检测器。生产测试阶段推荐优先保证单卡显存、CPU 内存和磁盘 IO。

推荐配置：

| 场景 | GPU 建议 | 数量 | CPU/内存 | 磁盘 |
| --- | --- | --- | --- | --- |
| 小规模生产测试，1-5 并发 | RTX 4090 24GB、L20 48GB 或同级 | 1 张 | 8-16 vCPU / 32GB RAM | 200GB SSD 起 |
| 更稳定的生产测试，视频较多 | L20 48GB 或 L40S 48GB | 1 张 | 16 vCPU / 64GB RAM | 500GB SSD 起 |
| 高并发或同时训练 | L20/L40S/A800 | 2 张起 | 32 vCPU / 128GB RAM | 1TB SSD 起 |

建议选择：`L20 48GB x 1`。原因是当前服务是推理服务，单卡 24GB 通常也可运行，但 48GB 显存能更稳地承载多模型、YOLO、视频关键帧处理和并发请求。若预算有限，可选 `RTX 4090 24GB x 1` 做生产测试。

## 3. 当前配置与完整性核查

### 3.1 Docker Compose

现有 `docker-compose.yml` 已定义：

- `mysql`: MySQL 8.0
- `redis`: Redis 7
- `etcd`: Milvus 依赖
- `minio`: Milvus 对象存储，同时也可作为业务图片存储
- `milvus`: Milvus standalone
- `rabbitmq`: RabbitMQ management
- `nginx`: Nginx

注意：当前 `docker-compose.yml` 中 `nginx` 依赖 `backend` 和 `ai-service`，但文件内没有定义这两个服务，也没有对应 Dockerfile。因此它不能直接作为“一键部署全部服务”的生产编排文件使用。

建议生产测试阶段：

1. Docker Compose 只启动中间件。
2. 后端使用 systemd 运行 `java -jar`。
3. AI 服务使用 systemd 运行 Python venv，直接访问宿主机 GPU。
4. Nginx 使用宿主机安装版本，或补充完整 Dockerfile 后再容器化。

### 3.2 后端配置

当前后端只有一个配置文件：

- `backend/src/main/resources/application.yml`

它包含本地地址、明文密码和局域网 IP，例如：

- MySQL: `jdbc:mysql://localhost:3306/dog_identification`
- Redis: `localhost:6379`，密码 `123456`
- RabbitMQ: `192.168.24.130:5672`
- AI: `http://localhost:8000/ai/v1`
- MinIO: `http://192.168.0.61:9000`
- JWT secret: 固定明文
- 腾讯地图 key: 固定明文

结论：默认 `application.yml` 仍偏本地开发；当前已补充生产 profile：

- `backend/src/main/resources/application-prod.yml`

生产配置通过环境变量注入 MySQL、Redis、RabbitMQ、MinIO、AI 服务地址、JWT、腾讯地图 key 等敏感项。生产启动时使用：

```bash
java -jar backend-1.0.0.jar --spring.profiles.active=prod
```

### 3.3 AI 服务配置

AI 服务配置入口：

- `ai-service/app/core/config.py`

支持从 `ai-service/.env` 读取配置，当前已补充示例文件：

- `ai-service/.env.example`

代码默认模型路径仍是 Windows 路径：

- 犬主模型：`D:/models/dog_convnext_arcface/dog_feature_extractor25.pth`
- 犬鼻纹模型：`D:/models/train/best_model.pth`
- 猫主模型：`D:/models/cat_convnext_arcface_kaggle/best_model.pth`
- YOLO：默认 `yolov8n.pt`，也可通过 `YOLO_MODEL_PATH` 指定本地文件

结论：AI 服务部署时复制 `ai-service/.env.example` 为 `.env`，并将模型路径改为服务器真实 Linux 绝对路径。

### 3.4 前端配置

Web 管理前端：

- `frontend/package.json`: `npm run build`
- `frontend/vite.config.ts`: 开发代理 `/api` 到后端，`/ai` 到 AI 服务
- `frontend/src/api/request.ts`: `baseURL` 固定为 `/api/v1`

结论：Web 前端生产部署适合使用 Nginx 相对路径转发，不强依赖 `.env.production`。

移动端/H5：

- `app/.env.example`
- `app/.env.development`
- `app/.env.production`
- `app/src/utils/request.ts`

结论：`app` 采用**固定公网 IP** 时，`app/.env.production` 中填写 `http://公网IP/api/v1`（经 Nginx 80 反代）。换 IP 须同步修改并重新打包 App。详见 `docs/固定公网IP与App配置说明.md`。

### 3.5 MySQL 建表脚本完整性

当前 SQL 文件：

- `docker/mysql/init.sql`
- `backend/src/main/resources/intiMysql.sql`
- `backend/src/main/resources/db/migration/V2__*.sql` 到 `V19__*.sql`

核查结论：

1. `docker/mysql/init.sql` 只包含基础表：`roles`、`users`、`user_roles`、`dogs`、`registrations`、`search_logs`，不包含后续猫相关表、品种表、`search_records` 等新增结构。
2. `backend/src/main/resources/intiMysql.sql` 比 `docker/mysql/init.sql` 稍新，但也不是完整最终库结构。
3. `db/migration/` 下的 V2-V19 脚本覆盖了后续结构演进，包括 `search_records`、`dog_breeds`、`cat_breeds`、`cats`、`cat_registrations`、地址字段、猫用户字段可空及逻辑删除字段等。
4. 后端 `pom.xml` 当前没有 Flyway 或 Liquibase 依赖，`application.yml` 也没有迁移配置，因此这些迁移脚本不会随 Spring Boot 自动执行。
5. 当前用于 Docker 初始化的 `docker/mysql/init.sql` 不完整，不能作为最终生产初始化脚本单独使用。

生产测试建议：

- 方案 A：使用 `scripts/init-production-mysql.sh` 初始化新库。脚本基于 `docker/mysql/init.sql`，并跳过会与基线重复的 V4、V9。
- 方案 B：补充 Flyway 依赖并以 `db/migration` 为准自动迁移。这是更推荐的长期方案。
- 方案 C：生成一份最终版全量 `schema.sql`，用于新库初始化；后续变更再切回迁移脚本。

生产测试阶段建议使用方案 A。详细说明见 `docs/MySQL生产初始化说明.md`。

## 4. 服务器目录规划

建议统一放在 `/opt/identification`：

```bash
sudo mkdir -p /opt/identification/{releases,backend,ai-service,frontend,models,uploads,logs,config,backup}
sudo mkdir -p /opt/identification/models/{dog,cat,yolo}
sudo mkdir -p /opt/identification/logs/{backend,ai-service,nginx}
sudo chown -R $USER:$USER /opt/identification
```

推荐模型目录：

```text
/opt/identification/models/
  dog/
    dog_feature_extractor.pth
    dog_nose_best_model.pth
  cat/
    cat_best_model.pth
  yolo/
    yolov8n.pt
```

业务上传文件目录：

```text
/opt/identification/uploads
```

如果启用 MinIO，业务图片主要存入 MinIO；本地上传目录仍保留作为降级和临时文件目录。

## 5. 模型上传方案

### 5.1 上传方式

在本地执行：

```bash
scp D:/models/dog_convnext_arcface/dog_feature_extractor25.pth user@SERVER_IP:/opt/identification/models/dog/dog_feature_extractor.pth
scp D:/models/train/best_model.pth user@SERVER_IP:/opt/identification/models/dog/dog_nose_best_model.pth
scp D:/models/cat_convnext_arcface_kaggle/best_model.pth user@SERVER_IP:/opt/identification/models/cat/cat_best_model.pth
scp yolov8n.pt user@SERVER_IP:/opt/identification/models/yolo/yolov8n.pt
```

如果模型较大且网络不稳定，推荐使用 `rsync`：

```bash
rsync -avP ./models/ user@SERVER_IP:/opt/identification/models/
```

### 5.2 AI 服务生产 `.env`

在服务器创建 `/opt/identification/ai-service/.env`：

```dotenv
APP_NAME=Dog Identification AI Service
DEBUG=false
DEVICE=cuda

USE_FINETUNED_MODEL=true
FINETUNED_MODEL_PATH=/opt/identification/models/dog/dog_feature_extractor.pth
FEATURE_DIM=512

NOSE_MODEL_ENABLED=true
NOSE_MODEL_PATH=/opt/identification/models/dog/dog_nose_best_model.pth
NOSE_FEATURE_DIM=512
NOSE_MILVUS_COLLECTION=dog_nose_features

CAT_FINETUNED_MODEL_PATH=/opt/identification/models/cat/cat_best_model.pth
CAT_FEATURE_DIM=512
CAT_USE_DETECTION=true
CAT_YOLO_CLASS_ID=15

USE_DETECTION=true
YOLO_MODEL=yolov8n.pt
YOLO_MODEL_PATH=/opt/identification/models/yolo/yolov8n.pt

UPLOAD_DIR=/tmp/identification-ai-uploads
MAX_FILE_SIZE=104857600

MILVUS_HOST=127.0.0.1
MILVUS_PORT=19530
MILVUS_COLLECTION=dog_features
MILVUS_CAT_COLLECTION=cat_features
MILVUS_CAT_NOSE_COLLECTION=cat_nose_features
```

注意：AI 服务会在启动时检查猫模型路径；猫模型不存在会导致猫特征提取器加载失败。若暂时不测猫功能，也建议先放置有效模型或临时调整业务入口。

## 6. Ubuntu 22.04 基础环境

### 6.1 系统依赖

```bash
sudo apt update
sudo apt install -y curl wget git unzip rsync vim ufw nginx \
  build-essential pkg-config \
  openjdk-21-jdk maven \
  python3 python3-venv python3-pip \
  ffmpeg
```

Node.js 建议使用 20 LTS：

```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs
node -v
npm -v
```

### 6.2 NVIDIA 驱动与 CUDA

确认 GPU：

```bash
lspci | grep -i nvidia
nvidia-smi
```

如果服务器镜像未预装驱动，按优云智算提供的镜像/驱动文档安装。安装后必须保证：

```bash
nvidia-smi
```

能看到 GPU、驱动版本和显存。

PyTorch 安装时应选择与服务器 CUDA/驱动匹配的版本。当前 `ai-service/requirements.txt` 写的是 `torch==2.10.0`、`torchvision==0.25.0`、`torchaudio==2.10.0`，部署前需要确认该版本在当前 Python/CUDA 环境可安装。若 pip 无法找到对应版本，应改为 PyTorch 官网推荐的稳定 CUDA wheel。

## 7. 中间件部署

### 7.1 MySQL

使用 Docker：

```bash
docker run -d --name identification-mysql \
  --restart unless-stopped \
  -e MYSQL_ROOT_PASSWORD='CHANGE_ME_ROOT_PASSWORD' \
  -e MYSQL_DATABASE=dog_identification \
  -e MYSQL_USER=dog_user \
  -e MYSQL_PASSWORD='CHANGE_ME_DOG_PASSWORD' \
  -p 127.0.0.1:3306:3306 \
  -v /opt/identification/data/mysql:/var/lib/mysql \
  mysql:8.0 \
  --character-set-server=utf8mb4 \
  --collation-server=utf8mb4_unicode_ci
```

初始化数据库：

```bash
MYSQL_HOST=127.0.0.1 \
MYSQL_PORT=3306 \
MYSQL_USER=root \
MYSQL_PASSWORD='CHANGE_ME_ROOT_PASSWORD' \
MYSQL_DATABASE=dog_identification \
bash scripts/init-production-mysql.sh
```

执行完成后检查关键表：

```sql
SHOW TABLES;
DESC users;
DESC dogs;
DESC registrations;
DESC search_records;
DESC cats;
DESC cat_registrations;
DESC dog_breeds;
DESC cat_breeds;
```

### 7.2 Redis

```bash
docker run -d --name identification-redis \
  --restart unless-stopped \
  -p 127.0.0.1:6379:6379 \
  -v /opt/identification/data/redis:/data \
  redis:7-alpine redis-server --appendonly yes --requirepass 'CHANGE_ME_REDIS_PASSWORD'
```

### 7.3 RabbitMQ

```bash
docker run -d --name identification-rabbitmq \
  --restart unless-stopped \
  -e RABBITMQ_DEFAULT_USER=admin \
  -e RABBITMQ_DEFAULT_PASS='CHANGE_ME_RABBITMQ_PASSWORD' \
  -p 127.0.0.1:5672:5672 \
  -p 127.0.0.1:15672:15672 \
  -v /opt/identification/data/rabbitmq:/var/lib/rabbitmq \
  rabbitmq:3-management-alpine
```

### 7.4 MinIO

```bash
docker run -d --name identification-minio \
  --restart unless-stopped \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD='CHANGE_ME_MINIO_PASSWORD' \
  -p 127.0.0.1:9000:9000 \
  -p 127.0.0.1:9001:9001 \
  -v /opt/identification/data/minio:/data \
  minio/minio:RELEASE.2023-03-20T20-16-18Z server /data --console-address ":9001"
```

后端会自动创建 `dog-identification` bucket 并设置读取策略。生产测试建议不要将 9000/9001 直接暴露公网，使用 Nginx 或内网访问。

### 7.5 Milvus Standalone

可继续使用当前 `docker-compose.yml` 中 etcd、minio、milvus 的组合，也可单独整理为 `docker-compose.infra.yml`。Milvus 对 AI 服务开放 `19530` 即可，生产测试建议只绑定内网或本机。

关键要求：

- AI 服务 `.env` 中 `MILVUS_HOST` 指向 Milvus 可访问地址。
- 向量集合不需要手工建，`ai-service/app/services/vector_service.py` 会在启动时创建。
- 当前集合包括 `dog_features_512` 或 `dog_features`、`dog_nose_features`、`cat_features`、`cat_nose_features`。

## 8. 后端部署

### 8.1 建议生产配置

新增或外置后端生产配置，示例 `/opt/identification/config/backend-application-prod.yml`：

```yaml
server:
  port: 8080
  servlet:
    context-path: /api/v1

spring:
  datasource:
    driver-class-name: com.mysql.cj.jdbc.Driver
    url: jdbc:mysql://127.0.0.1:3306/dog_identification?useUnicode=true&characterEncoding=utf8&useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true
    username: dog_user
    password: CHANGE_ME_DOG_PASSWORD
  data:
    redis:
      host: 127.0.0.1
      port: 6379
      password: CHANGE_ME_REDIS_PASSWORD
      database: 3
      timeout: 5000
  rabbitmq:
    host: 127.0.0.1
    port: 5672
    username: admin
    password: CHANGE_ME_RABBITMQ_PASSWORD
    virtual-host: /

ai:
  service:
    url: http://127.0.0.1:8000/ai/v1
    timeout: 30000

file:
  upload:
    path: /opt/identification/uploads
    max-size: 104857600
    allowed-types: jpg,jpeg,png,mp4,avi

minio:
  endpoint: http://127.0.0.1:9000
  accessKey: minioadmin
  secretKey: CHANGE_ME_MINIO_PASSWORD
  bucketName: dog-identification
  enabled: true

jwt:
  secret: CHANGE_ME_LONG_RANDOM_SECRET
  expiration: 86400000

tencent:
  map:
    key: CHANGE_ME_TENCENT_MAP_KEY
```

启动时通过 `--spring.config.additional-location` 加载外部配置：

```bash
java -jar /opt/identification/backend/backend-1.0.0.jar \
  --spring.profiles.active=prod \
  --spring.config.additional-location=file:/opt/identification/config/backend-application-prod.yml
```

### 8.2 构建与上传

在本地或服务器构建：

```bash
cd backend
mvn clean package -DskipTests
```

上传：

```bash
scp backend/target/backend-1.0.0.jar user@SERVER_IP:/opt/identification/backend/backend-1.0.0.jar
```

### 8.3 systemd

创建 `/etc/systemd/system/identification-backend.service`：

```ini
[Unit]
Description=Identification Backend
After=network.target

[Service]
Type=simple
WorkingDirectory=/opt/identification/backend
ExecStart=/usr/bin/java -jar /opt/identification/backend/backend-1.0.0.jar --spring.profiles.active=prod --spring.config.additional-location=file:/opt/identification/config/backend-application-prod.yml
Restart=always
RestartSec=5
StandardOutput=append:/opt/identification/logs/backend/stdout.log
StandardError=append:/opt/identification/logs/backend/stderr.log

[Install]
WantedBy=multi-user.target
```

启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now identification-backend
sudo systemctl status identification-backend
```

## 9. AI 服务部署

### 9.1 创建虚拟环境

```bash
cd /opt/identification/ai-service
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

如果 `torch==2.10.0` 无法安装，按服务器 CUDA 版本安装 PyTorch 官方 wheel，再安装其余依赖：

```bash
pip install -r requirements.txt --no-deps
```

随后手工补齐缺失依赖，或调整 `requirements.txt`。

### 9.2 启动测试

```bash
cd /opt/identification/ai-service
source venv/bin/activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

健康检查：

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/docs
```

### 9.3 systemd

创建 `/etc/systemd/system/identification-ai.service`：

```ini
[Unit]
Description=Identification AI Service
After=network.target

[Service]
Type=simple
WorkingDirectory=/opt/identification/ai-service
Environment=PYTHONUNBUFFERED=1
ExecStart=/opt/identification/ai-service/venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5
StandardOutput=append:/opt/identification/logs/ai-service/stdout.log
StandardError=append:/opt/identification/logs/ai-service/stderr.log

[Install]
WantedBy=multi-user.target
```

启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now identification-ai
sudo systemctl status identification-ai
```

## 10. 前端部署

### 10.1 Web 管理前端

构建：

```bash
cd frontend
npm ci
npm run build
```

上传：

```bash
rsync -av --delete frontend/dist/ user@SERVER_IP:/opt/identification/frontend/
```

由于当前 Web 前端使用 `/api/v1` 相对路径，Nginx 正确转发 `/api/` 即可。

### 10.2 uni-app H5

修改 `app/.env.production`（固定公网 IP + HTTP 示例，与 Nginx 监听 IP 一致）：

```dotenv
VITE_API_BASE_URL=http://你的固定公网IP/api/v1
VITE_STATIC_BASE_URL=http://你的固定公网IP/api/v1
```

若已使用 HTTPS 域名，将 `http` 改为 `https` 并替换为域名即可。

构建 H5：

```bash
cd app
npm ci
npm run build:h5
```

构建产物按 uni-app 输出目录上传到 Nginx 对应静态目录。如果是 Android/iOS App，则需要在打包前确认接口地址为生产域名，并检查原生插件依赖。

## 11. Nginx 配置

建议宿主机 Nginx 配置 `/etc/nginx/conf.d/identification.conf`：

```nginx
server {
    listen 80;
    server_name 你的固定公网IP;

    client_max_body_size 100m;

    root /opt/identification/frontend;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }

    location /ai/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
```

检查并重载：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

HTTPS 建议使用正式域名后配置 Let's Encrypt：

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d YOUR_DOMAIN
```

## 12. 防火墙与安全建议

只开放：

- `22`: SSH，建议限制来源 IP
- `80`: HTTP
- `443`: HTTPS

不要直接向公网开放：

- `3306`: MySQL
- `6379`: Redis
- `5672`、`15672`: RabbitMQ
- `9000`、`9001`: MinIO
- `19530`: Milvus
- `8080`: 后端
- `8000`: AI 服务

示例：

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

生产测试前必须替换：

- MySQL root 密码和业务账号密码
- Redis 密码
- RabbitMQ 密码
- MinIO 密码
- JWT secret
- 腾讯地图 key
- 前端生产 API 地址

## 13. 推荐部署顺序

1. 创建服务器目录 `/opt/identification`。
2. 安装系统依赖、Java 21、Node.js、Python、Docker、Nginx、NVIDIA 驱动。
3. 上传代码或 release 包。
4. 上传 AI 模型到 `/opt/identification/models`。
5. 创建 AI 服务 `.env`。
6. 启动 MySQL、Redis、RabbitMQ、MinIO、Milvus。
7. 初始化 MySQL 表结构，按顺序执行基础 SQL 和 V2-V19 迁移。
8. 构建并启动 AI 服务，检查 `/health`。
9. 构建并启动后端，检查 `/api/v1/health` 或 Swagger。
10. 构建前端并配置 Nginx。
11. 使用 Web 和 App 进行登录、注册、上传图片、检索测试。
12. 检查日志、数据库、MinIO 文件和 Milvus collection。

## 14. 验证清单

### 14.1 中间件

```bash
docker ps
mysql -h127.0.0.1 -udog_user -p dog_identification -e "SHOW TABLES;"
redis-cli -a CHANGE_ME_REDIS_PASSWORD ping
curl http://127.0.0.1:9000/minio/health/live
```

### 14.2 AI 服务

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/ai/v1/test/extract
```

实际特征提取需上传图片：

```bash
curl -X POST "http://127.0.0.1:8000/ai/v1/features/extract" \
  -F "file=@test.jpg" \
  -F "vector_type=FRONT"
```

### 14.3 后端

```bash
curl http://127.0.0.1:8080/api/v1/swagger-ui.html
curl http://127.0.0.1:8080/api/v1/health
```

如果健康检查路径与实际 Controller 不一致，以 `backend/src/main/java/com/dogidentification/controller/HealthCheckController.java` 为准。

### 14.4 Nginx

```bash
curl http://你的固定公网IP/
curl http://你的固定公网IP/api/v1/swagger-ui.html
curl http://你的固定公网IP/ai/health
```

## 15. 当前上线前必须处理的问题

1. `docker-compose.yml` 不是完整生产编排：引用了未定义的 `backend` 和 `ai-service`。
2. 默认 `application.yml` 仍包含本地开发值；生产测试请使用 `application-prod.yml` 并通过环境变量传入真实密钥。
3. `db/migration` 脚本目前不会自动执行，因为后端未接入 Flyway/Liquibase；新库初始化先使用 `scripts/init-production-mysql.sh`。
4. `ai-service/requirements.txt` 中 PyTorch 版本需在服务器上实际验证可安装。
5. `app/.env.production` 和 `ai-service/.env.example` 仍含占位符，正式部署前必须替换为真实域名、模型路径和服务地址。

## 16. 后续建议

建议在部署前补充以下工程化文件：

- `backend/src/main/resources/application-dev.yml`
- `frontend/.env.production`，如后续需要从环境变量读取 API 地址
- `docker-compose.infra.yml`，只编排中间件
- `docker-compose.prod.yml`，完整编排 Nginx、backend、ai-service 和中间件
- Flyway 依赖和迁移配置，确保 `db/migration` 自动执行
- 最终版数据库初始化脚本 `docs/schema-final.sql` 或 `docker/mysql/schema.sql`，替代当前脚本式初始化

生产测试阶段可以先按本文 systemd 方案部署，等验证稳定后再统一容器化。
