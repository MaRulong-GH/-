# 固定公网 IP 方案（生产测试 / App）

本文说明：在云服务器绑定**长期不变的公网 IP**（弹性公网 IP 等）时，如何让 **uni-app 打包的 App** 稳定访问后端，且**重启手机、重启服务**后仍可用（只要 IP 与 Nginx 配置不变）。

## 1. 架构约定

- 浏览器与手机 App 只访问 **`http://固定公网IP`** 的 **80** 端口。
- **Nginx** 将：
  - `/api/` 转发到本机后端 `127.0.0.1:8080`（Spring `context-path` 为 `/api/v1`）；
  - `/ai/` 转发到本机 AI `127.0.0.1:8000`；
  - `/` 提供管理端静态页（可选）。
- **不要**把 `3306`、`6379`、`8080`、`8000` 等对公网全开放（数据库与直连后端仅内网或 SSH 隧道）。

## 2. App 端配置（必须）

文件：`app/.env.production`

```dotenv
# 须与 Nginx 对外端口一致；无 SSL 时用 http
VITE_API_BASE_URL=http://你的固定公网IP/api/v1
VITE_STATIC_BASE_URL=http://你的固定公网IP/api/v1
```

说明：

- 路径必须带 **`/api/v1`**，与后端 `server.servlet.context-path` 一致。
- 修改后需 **重新执行发行打包**（HBuilderX 云打包 / `build:app`），安装包内才会是新地址。

当前仓库示例 IP（你方服务器）：`117.50.34.170`；若更换机器或 IP，请改此处并重新打包 App。

## 3. 云安全组

至少放行：

- `22`：SSH（建议限制来源 IP）
- `80`：HTTP（App 与浏览器访问入口）

## 4. Android 与 HTTP

使用 **HTTP + IP** 时，部分 Android 版本会限制明文流量。请在 **HBuilderX `manifest.json`** 的 Android 发行相关选项中开启 **允许 HTTP（明文）**，或后续改为 **HTTPS + 域名**。

## 5. 与「域名 + HTTPS」的关系

固定 IP 适合生产测试；正式上架仍建议：**域名 + HTTPS**，App 内写域名，换机时只改 DNS，可减少重装包次数。
