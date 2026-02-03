@echo off
echo ==========================================
echo   宠物犬识别服务系统 - 启动脚本
echo ==========================================

REM 检查Docker是否运行
docker info >nul 2>&1
if errorlevel 1 (
    echo 错误: Docker未运行，请先启动Docker
    exit /b 1
)

REM 启动基础设施
echo 正在启动基础设施服务...
docker-compose up -d mysql redis milvus etcd minio rabbitmq

echo 等待服务启动...
timeout /t 10 /nobreak >nul

REM 检查服务状态
echo 检查服务状态...
docker-compose ps

echo.
echo ==========================================
echo   服务启动完成！
echo ==========================================
echo.
echo 服务地址:
echo   - MySQL: localhost:3306
echo   - Redis: localhost:6379
echo   - Milvus: localhost:19530
echo   - RabbitMQ管理界面: http://localhost:15672
echo.
echo 下一步:
echo   1. 启动后端服务: cd backend ^&^& mvn spring-boot:run
echo   2. 启动AI服务: cd ai-service ^&^& python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
echo   3. 启动前端: cd frontend ^&^& npm run dev
echo.

pause

