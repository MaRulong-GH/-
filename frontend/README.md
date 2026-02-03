# 前端项目说明

## 环境要求

- Node.js >= 18.0.0
- npm >= 9.0.0

## 安装依赖

```bash
npm install
```

## 启动开发服务器

```bash
npm run dev
```

## 构建生产版本

```bash
npm run build
```

## 预览生产构建

```bash
npm run preview
```

## 常见问题

### 1. crypto.getRandomValues is not a function

**原因**: Node.js 版本过低，Vite 5 需要 Node.js 18+

**解决方案**:
1. 升级 Node.js 到 18+ 版本
2. 或使用 nvm 切换 Node.js 版本：
   ```bash
   nvm install 18
   nvm use 18
   ```

### 2. 端口被占用

修改 `vite.config.ts` 中的 `server.port` 配置

### 3. 依赖安装失败

```bash
# 清除缓存
npm cache clean --force

# 删除 node_modules 和 package-lock.json
rm -rf node_modules package-lock.json

# 重新安装
npm install
```

## 项目结构

```
frontend/
├── src/
│   ├── api/          # API 接口
│   ├── views/        # 页面组件
│   │   ├── portal/   # 门户页面
│   │   ├── user/     # 用户端页面
│   │   └── admin/    # 管理后台页面
│   ├── stores/       # 状态管理
│   ├── router/       # 路由配置
│   ├── types/        # 类型定义
│   └── App.vue       # 根组件
├── package.json
└── vite.config.ts
```

