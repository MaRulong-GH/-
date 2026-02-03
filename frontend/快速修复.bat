@echo off
echo ==========================================
echo   前端启动错误修复脚本
echo ==========================================
echo.

echo 步骤1: 检查 Node.js 版本...
node --version
echo.

echo 步骤2: 清理旧的依赖...
if exist node_modules (
    echo 删除 node_modules...
    rmdir /s /q node_modules
)

if exist package-lock.json (
    echo 删除 package-lock.json...
    del package-lock.json
)

echo.
echo 步骤3: 清除 npm 缓存...
call npm cache clean --force

echo.
echo 步骤4: 重新安装依赖...
call npm install

echo.
echo ==========================================
echo   修复完成！
echo ==========================================
echo.
echo 如果问题仍然存在，请检查 Node.js 版本：
echo   - Vite 5 需要 Node.js 18+
echo   - 当前版本: 
node --version
echo.
echo 如果版本低于 18，请升级 Node.js 后重试
echo.
pause

