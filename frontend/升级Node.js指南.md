# Node.js 升级指南

## 当前情况
- 当前 Node.js 版本: v16.20.2
- Vite 5 要求: Node.js 18+
- 已降级到 Vite 4，兼容 Node.js 16+

## 方案选择

### 方案1：继续使用 Node.js 16 + Vite 4（当前方案）
✅ 已自动降级到 Vite 4，可以立即使用
- 无需升级 Node.js
- 功能完全正常
- 适合快速开发

### 方案2：升级到 Node.js 18+（推荐长期使用）

#### Windows 升级步骤：

1. **下载 Node.js 18 LTS**
   - 访问: https://nodejs.org/
   - 下载 Windows Installer (.msi) - LTS 版本（推荐 18.x 或 20.x）
   - 运行安装程序，按提示安装

2. **验证安装**
   ```bash
   node --version
   npm --version
   ```

3. **使用 nvm-windows（推荐，可管理多个版本）**
   ```bash
   # 安装 nvm-windows
   # 下载: https://github.com/coreybutler/nvm-windows/releases
   
   # 安装 Node.js 18
   nvm install 18.20.0
   nvm use 18.20.0
   
   # 验证
   node --version
   ```

4. **升级后恢复 Vite 5**
   ```bash
   npm install vite@^5.0.11 @vitejs/plugin-vue@^4.5.2 --save-dev
   ```

#### Mac/Linux 升级步骤：

1. **使用 nvm（推荐）**
   ```bash
   # 安装 nvm（如果未安装）
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
   
   # 重新加载 shell
   source ~/.bashrc
   
   # 安装 Node.js 18
   nvm install 18
   nvm use 18
   nvm alias default 18
   
   # 验证
   node --version
   ```

2. **或直接下载安装**
   - 访问: https://nodejs.org/
   - 下载对应系统的安装包

## 升级后的优势

- ✅ 支持最新的 Vite 5（性能更好）
- ✅ 支持最新的 npm 特性
- ✅ 更好的 TypeScript 支持
- ✅ 更好的 ES 模块支持
- ✅ 长期维护支持

## 注意事项

- 升级 Node.js 后，需要重新安装依赖：
  ```bash
  rm -rf node_modules package-lock.json
  npm install
  ```

- 如果使用 nvm，可以在不同项目间切换 Node.js 版本

