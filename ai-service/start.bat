@echo off
echo ==========================================
echo   AI服务启动脚本
echo ==========================================
echo.

REM 检查虚拟环境
if exist venv\Scripts\activate.bat (
    echo 激活虚拟环境...
    call venv\Scripts\activate
) else (
    echo 警告: 未找到虚拟环境，使用系统Python
)

echo.
echo 检查Python版本...
python --version

echo.
echo 启动AI服务...
echo 服务地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause

