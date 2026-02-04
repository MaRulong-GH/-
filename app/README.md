# 宠物犬识别 APP

基于 uni-app 开发的跨平台移动端应用，支持 iOS、Android、H5 和微信小程序。

## 技术栈

- **框架**: uni-app + Vue 3
- **语言**: TypeScript
- **构建工具**: Vite
- **状态管理**: Pinia
- **UI**: 自定义组件

## 功能特性

- 🔐 用户注册/登录
- 🐕 宠物档案管理
- 📷 图片/视频注册宠物特征
- 🔍 AI识别寻找宠物主人
- 👤 个人中心

## 项目结构

```
app/
├── src/
│   ├── api/              # API接口
│   ├── pages/            # 页面
│   │   ├── index/        # 首页
│   │   ├── login/        # 登录
│   │   ├── register/     # 注册
│   │   ├── search/       # 搜索
│   │   ├── dog/          # 宠物管理
│   │   └── user/         # 用户中心
│   ├── stores/           # Pinia状态管理
│   ├── utils/            # 工具函数
│   ├── static/           # 静态资源
│   ├── App.vue           # 根组件
│   └── main.ts           # 入口文件
├── manifest.json         # 应用配置
├── pages.json            # 页面路由
├── package.json
└── vite.config.ts
```

## 开发指南

### 环境要求

- Node.js >= 16
- HBuilderX（推荐）或 CLI 开发

### 方式一：HBuilderX 开发（推荐）

1. 下载并安装 [HBuilderX](https://www.dcloud.io/hbuilderx.html)
2. 打开 HBuilderX，选择 `文件` -> `导入` -> `从本地目录导入`
3. 选择 `app` 目录
4. 点击 `运行` -> 选择目标平台：
   - 运行到浏览器（H5）
   - 运行到手机模拟器
   - 运行到真机

### 方式二：CLI 开发

```bash
# 进入app目录
cd app

# 安装依赖
npm install

# H5开发
npm run dev:h5

# 微信小程序开发
npm run dev:mp-weixin

# APP开发（需要HBuilderX）
npm run dev:app
```

### 构建发布

```bash
# 构建H5
npm run build:h5

# 构建微信小程序
npm run build:mp-weixin

# 构建APP（需要HBuilderX云打包或本地打包）
npm run build:app
```

## 配置说明

### API地址配置

修改 `src/utils/request.ts` 中的 `BASE_URL`:

```typescript
// 开发环境
const BASE_URL = 'http://localhost:8080/api/v1'

// 生产环境
const BASE_URL = 'https://your-domain.com/api/v1'
```

### 应用配置

修改 `manifest.json`:

- `appid`: 应用ID（发布时需要在DCloud开发者中心申请）
- `mp-weixin.appid`: 微信小程序AppID
- `app-plus.distribute`: APP打包配置

## TabBar 图标

需要在 `src/static/tabbar/` 目录下放置以下图标文件：

- `home.png` / `home-active.png` - 首页图标
- `search.png` / `search-active.png` - 搜索图标
- `pet.png` / `pet-active.png` - 宠物图标
- `user.png` / `user-active.png` - 用户图标

图标规格：
- 尺寸：81×81 像素
- 格式：PNG（透明背景）
- 普通状态：灰色
- 选中状态：主题色

## 打包发布

### iOS

1. 需要 Apple 开发者账号
2. 在 HBuilderX 中配置证书
3. 云打包或本地打包

### Android

1. 在 HBuilderX 中云打包或本地打包
2. 可以生成 APK 或 AAB 格式

### 微信小程序

1. 构建后在微信开发者工具中打开
2. 上传并发布

### H5

1. 构建后将 `dist/build/h5` 部署到服务器
2. 配置 Nginx 反向代理

## 注意事项

1. **后端API**: 确保后端服务已启动并可访问
2. **跨域问题**: H5开发时需要配置代理或后端支持CORS
3. **真机调试**: 需要手机和电脑在同一局域网
4. **权限配置**: APP打包时需要配置相机、相册等权限

## 常见问题

### 1. 网络请求失败

- 检查 `BASE_URL` 配置是否正确
- 检查后端服务是否启动
- H5开发检查是否有跨域问题

### 2. 图片/视频无法上传

- 检查后端文件上传接口
- 检查文件大小限制
- APP需要申请存储权限

### 3. 真机调试连接失败

- 确保手机和电脑在同一WiFi
- 检查防火墙设置
- 尝试使用USB连接

## 相关链接

- [uni-app 官方文档](https://uniapp.dcloud.net.cn/)
- [Vue 3 文档](https://cn.vuejs.org/)
- [Pinia 文档](https://pinia.vuejs.org/zh/)
