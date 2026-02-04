# NVM (Node Version Manager) 使用说明

## 📋 已安装的版本

- ✅ Node.js 20.19.5 (LTS)
- ✅ Node.js 16.20.2

当前使用版本：**Node.js 20.19.5**

---

## 🚀 常用命令

### 查看版本

```bash
# 查看已安装的版本
nvm list

# 查看可用的版本
nvm list available

# 查看当前使用的版本
node -v
npm -v
```

### 切换版本

```bash
# 切换到 Node.js 20
nvm use 20
# 或指定完整版本号
nvm use 20.19.5

# 切换到 Node.js 16
nvm use 16
# 或指定完整版本号
nvm use 16.20.2
```

### 安装新版本

```bash
# 安装最新版本
nvm install latest

# 安装指定版本
nvm install 18.20.0

# 安装 LTS 版本
nvm install --lts
```

### 卸载版本

```bash
# 卸载指定版本
nvm uninstall 16.20.2
```

### 设置默认版本

```bash
# 设置默认使用 Node.js 20
nvm alias default 20

# 查看所有别名
nvm alias
```

---

## 💡 使用场景

### 场景1：开发 uni-app 项目（需要 Node.js 20+）

```bash
# 切换到 Node.js 20
nvm use 20

# 进入项目目录
cd D:\cy_work1\Identification\app

# 安装依赖
npm install

# 启动开发服务器
npm run dev:h5
```

### 场景2：运行旧项目（需要 Node.js 16）

```bash
# 切换到 Node.js 16
nvm use 16

# 进入项目目录
cd 项目目录

# 安装依赖
npm install

# 运行项目
npm start
```

---

## ⚠️ 注意事项

1. **每个版本独立的 npm 包**
   - 切换版本后，需要重新安装项目的 `node_modules`
   - 全局安装的包不会跨版本共享

2. **项目特定版本**
   - 可以在项目根目录创建 `.nvmrc` 文件指定版本：
     ```
     20
     ```
   - 然后使用 `nvm use` 自动切换

3. **环境变量**
   - nvm 会自动管理 PATH 环境变量
   - 切换版本后，新的命令行窗口会自动使用新版本

4. **权限问题**
   - 如果遇到权限问题，请以管理员身份运行命令行

---

## 🔧 常见问题

### Q: 切换版本后，npm 命令找不到？

A: 关闭当前命令行窗口，重新打开即可。

### Q: 如何为项目设置默认版本？

A: 在项目根目录创建 `.nvmrc` 文件，写入版本号（如 `20`），然后运行 `nvm use`。

### Q: 全局安装的包在哪里？

A: 每个 Node.js 版本的全局包是独立的，位于：
- `C:\Users\您的用户名\AppData\Roaming\npm`（Node.js 20）
- 或 nvm 安装目录下的对应版本文件夹

---

## 📚 更多信息

- NVM-Windows 官方文档：https://github.com/coreybutler/nvm-windows
- Node.js 官方下载：https://nodejs.org/
