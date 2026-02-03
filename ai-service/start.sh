#!/bin/bash

echo "=========================================="
echo "  AI服务启动脚本"
echo "=========================================="
echo ""

# 检查虚拟环境
if [ -d "venv" ]; then
    echo "激活虚拟环境..."
    source venv/bin/activate
else
    echo "警告: 未找到虚拟环境，使用系统Python"
fi

echo ""
echo "检查Python版本..."
python3 --version

echo ""
echo "启动AI服务..."
echo "服务地址: http://localhost:8000"
echo "API文档: http://localhost:8000/docs"
echo ""

python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

