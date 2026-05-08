import { useUserStore } from '../stores/user'

/**
 * 封装uni-app请求
 *
 * 基础地址来自环境变量（部署友好）：
 *   .env.development / .env.production / .env.*.local
 *   VITE_API_BASE_URL      — 后端 API 根路径
 *   VITE_STATIC_BASE_URL   — 可选；留空则与 API 同源
 * 示例见项目根目录 .env.example
 */
function trimTrailingSlash(url: string): string {
  return url.replace(/\/+$/, '')
}

const devFallback = 'http://127.0.0.1:8080/api/v1'

export const BASE_URL = trimTrailingSlash(
  import.meta.env.VITE_API_BASE_URL || devFallback
)

export const STATIC_URL = trimTrailingSlash(
  import.meta.env.VITE_STATIC_BASE_URL || import.meta.env.VITE_API_BASE_URL || devFallback
)

/**
 * 获取完整的图片URL
 * 统一通过 API 服务的 /files/proxy 代理访问图片，确保手机/外网客户端可达
 * @param path 图片路径（完整URL、代理相对路径、对象名等）
 * @returns 完整URL
 */
export function getImageUrl(path?: string): string {
  if (!path) {
    return ''
  }

  // 1. 后端新数据格式：/files/proxy/xxx 或 /uploads/xxx → 直接拼接 STATIC_URL
  if (path.startsWith('/files/') || path.startsWith('/uploads/')) {
    return STATIC_URL + path
  }

  // 2. 完整 URL（兼容历史 MinIO 直连地址，例如 http://192.168.24.130:9000/dog-identification/xxx）
  if (path.startsWith('http://') || path.startsWith('https://')) {
    // 尝试从 MinIO URL 中提取 objectName，重写为 API 代理地址
    // 形如 http://host:9000/{bucket}/{objectName}
    const minioMatch = path.match(/^https?:\/\/[^/]+\/[^/]+\/(.+)$/)
    if (minioMatch && /:\d{4,5}\//.test(path)) {
      // 带端口号的 URL（典型 MinIO 端点），转为代理路径
      return `${STATIC_URL}/files/proxy/${minioMatch[1]}`
    }
    // 真正的外链（如 https 公网图片）原样返回
    return path
  }

  // 3. 旧数据兼容：纯 objectName（如 2/2026/04/20/xxx.jpg）→ 走代理
  const normalizedPath = path.startsWith('/') ? path.substring(1) : path
  return `${STATIC_URL}/files/proxy/${normalizedPath}`
}

interface RequestOptions {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  data?: any
  header?: Record<string, string>
  showLoading?: boolean
  showError?: boolean
}

interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

// 获取token
function getToken(): string {
  return uni.getStorageSync('token') || ''
}

let unauthorizedModalLock = false

/** Token 失效 / 未授权：清登录态并提示重新登录 */
export function handleUnauthorized(message?: string) {
  if (unauthorizedModalLock) {
    return
  }
  unauthorizedModalLock = true
  try {
    useUserStore().clearLoginState()
  } catch (e) {
    uni.removeStorageSync('token')
    uni.removeStorageSync('userInfo')
  }
  const content = message && message.trim()
    ? message.trim()
    : '登录已过期，请重新登录后再试'
  uni.showModal({
    title: '登录已过期',
    content,
    showCancel: false,
    confirmText: '去登录',
    success: () => {
      uni.reLaunch({ url: '/pages/login/login' })
    },
    complete: () => {
      setTimeout(() => {
        unauthorizedModalLock = false
      }, 800)
    }
  })
}

// 统一请求方法
export function request<T = any>(options: RequestOptions): Promise<ApiResponse<T>> {
  const {
    url,
    method = 'GET',
    data,
    header = {},
    showLoading = true,
    showError = true
  } = options

  return new Promise((resolve, reject) => {
    // 显示loading
    if (showLoading) {
      uni.showLoading({ title: '加载中...', mask: true })
    }

    // 设置请求头
    const token = getToken()
    const requestHeader: Record<string, string> = {
      'Content-Type': 'application/json',
      ...header
    }
    
    if (token) {
      requestHeader['Authorization'] = `Bearer ${token}`
    }

    uni.request({
      url: BASE_URL + url,
      method,
      data,
      header: requestHeader,
      success: (res: any) => {
        if (showLoading) {
          uni.hideLoading()
        }

        if (res.statusCode === 401) {
          handleUnauthorized(
            typeof res.data === 'object' && res.data && (res.data as ApiResponse).message
              ? (res.data as ApiResponse).message
              : undefined
          )
          reject(res.data || { code: 401, message: '未授权' })
          return
        }

        // Spring Security 在 JWT 无效/过期且未建立登录态时，历史上常直接返回 HTTP 403（匿名访问被拒绝）
        if (res.statusCode === 403) {
          let authLike403 = false
          let msg403: string | undefined
          const raw = res.data
          if (raw && typeof raw === 'object' && typeof (raw as ApiResponse).code === 'number') {
            const c = (raw as ApiResponse).code
            msg403 = (raw as ApiResponse).message
            if (c === 401) {
              authLike403 = true
            } else if (c === 403 && msg403 && /未登录|登录已过期|token|JWT|凭证/i.test(msg403)) {
              authLike403 = true
            }
          } else if (typeof raw === 'string') {
            try {
              const o = JSON.parse(raw) as ApiResponse
              if (typeof o.code === 'number') {
                msg403 = o.message
                if (o.code === 401) {
                  authLike403 = true
                } else if (o.code === 403 && msg403 && /未登录|登录已过期|token|JWT|凭证/i.test(msg403)) {
                  authLike403 = true
                }
              }
            } catch {
              // 非 JSON（例如网关 HTML），带 token 访问受保护接口时多为鉴权失败，按过期处理
              if (token) {
                authLike403 = true
              }
            }
          } else if (token) {
            authLike403 = true
          }
          if (authLike403) {
            handleUnauthorized(msg403)
            reject((raw && typeof raw === 'object' ? raw : { code: 401, message: msg403 || '未授权' }) as ApiResponse)
            return
          }
        }

        const response = res.data as ApiResponse<T>
        if (!response || typeof response.code !== 'number') {
          if (showError) {
            uni.showToast({ title: '服务响应异常', icon: 'none' })
          }
          reject(response)
          return
        }

        // 请求成功
        if (response.code === 200) {
          resolve(response)
        } else if (response.code === 401) {
          handleUnauthorized(response.message)
          reject(response)
        } else {
          // 其他错误
          if (showError) {
            uni.showToast({
              title: response.message || '请求失败',
              icon: 'none'
            })
          }
          reject(response)
        }
      },
      fail: (err) => {
        if (showLoading) {
          uni.hideLoading()
        }
        
        if (showError) {
          uni.showToast({
            title: '网络错误，请稍后重试',
            icon: 'none'
          })
        }
        reject(err)
      }
    })
  })
}

// 上传文件
export function uploadFile(options: {
  url: string
  filePath: string
  name?: string
  formData?: Record<string, any>
  showLoading?: boolean
  showError?: boolean
}): Promise<ApiResponse> {
  const {
    url,
    filePath,
    name = 'file',
    formData = {},
    showLoading = true,
    showError = true
  } = options

  return new Promise((resolve, reject) => {
    if (showLoading) {
      uni.showLoading({ title: '上传中...', mask: true })
    }

    const token = getToken()
    const header: Record<string, string> = {}
    
    if (token) {
      header['Authorization'] = `Bearer ${token}`
    }

    uni.uploadFile({
      url: BASE_URL + url,
      filePath,
      name,
      formData,
      header,
      success: (res) => {
        if (showLoading) {
          uni.hideLoading()
        }

        if (res.statusCode === 401) {
          let msg: string | undefined
          try {
            const body = JSON.parse(res.data as string) as ApiResponse
            msg = body.message
          } catch {
            // ignore
          }
          handleUnauthorized(msg)
          reject({ code: 401, message: msg || '未授权' })
          return
        }

        if (res.statusCode === 403) {
          let msg: string | undefined
          let code: number | undefined
          try {
            const body = JSON.parse(res.data as string) as ApiResponse
            code = body.code
            msg = body.message
          } catch {
            // ignore
          }
          const authLike =
            code === 401 ||
            (code === 403 && msg && /未登录|登录已过期|token|JWT|凭证/i.test(msg)) ||
            (!!token && code === undefined)
          if (authLike) {
            handleUnauthorized(msg)
            reject({ code: 401, message: msg || '未授权' })
            return
          }
        }

        try {
          const response = JSON.parse(res.data as string) as ApiResponse
          if (response.code === 200) {
            resolve(response)
          } else if (response.code === 401) {
            handleUnauthorized(response.message)
            reject(response)
          } else {
            if (showError) {
              uni.showToast({
                title: response.message || '上传失败',
                icon: 'none'
              })
            }
            reject(response)
          }
        } catch (e) {
          reject(e)
        }
      },
      fail: (err) => {
        if (showLoading) {
          uni.hideLoading()
        }
        
        uni.showToast({
          title: '上传失败',
          icon: 'none'
        })
        reject(err)
      }
    })
  })
}

// 快捷方法
export const get = <T = any>(url: string, data?: any, options?: Partial<RequestOptions>) => 
  request<T>({ url, method: 'GET', data, ...options })

export const post = <T = any>(url: string, data?: any, options?: Partial<RequestOptions>) => 
  request<T>({ url, method: 'POST', data, ...options })

export const put = <T = any>(url: string, data?: any, options?: Partial<RequestOptions>) => 
  request<T>({ url, method: 'PUT', data, ...options })

export const del = <T = any>(url: string, data?: any, options?: Partial<RequestOptions>) => 
  request<T>({ url, method: 'DELETE', data, ...options })

export default {
  request,
  uploadFile,
  get,
  post,
  put,
  del
}
