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
 * 后端现在返回完整URL（支持MinIO和本地存储），此函数主要用于兼容处理
 * @param path 图片路径（完整URL或相对路径）
 * @returns 完整URL
 */
export function getImageUrl(path?: string): string {
  if (!path) {
    console.warn('getImageUrl: 图片路径为空')
    return ''
  }
  
  // 如果已经是完整URL则直接返回（包括MinIO的URL）
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path
  }
  
  // 兼容旧数据：后端静态资源映射 /api/v1/uploads/**
  // 相对路径格式：userId/yyyy/MM/dd/filename.jpg → STATIC_URL + /uploads/...
  const normalizedPath = path.startsWith('/') ? path.substring(1) : path
  const fullUrl = `${STATIC_URL}/uploads/${normalizedPath}`
  
  return fullUrl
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

        const response = res.data as ApiResponse<T>

        // 请求成功
        if (response.code === 200) {
          resolve(response)
        } else if (response.code === 401) {
          // 未授权，跳转登录
          uni.removeStorageSync('token')
          uni.removeStorageSync('userInfo')
          uni.showToast({
            title: '请重新登录',
            icon: 'none'
          })
          setTimeout(() => {
            uni.reLaunch({ url: '/pages/login/login' })
          }, 1500)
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
}): Promise<ApiResponse> {
  const {
    url,
    filePath,
    name = 'file',
    formData = {},
    showLoading = true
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

        try {
          const response = JSON.parse(res.data) as ApiResponse
          if (response.code === 200) {
            resolve(response)
          } else {
            uni.showToast({
              title: response.message || '上传失败',
              icon: 'none'
            })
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
