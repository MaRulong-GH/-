/**
 * 原生插件 dog-detector 的 JS 桥（须放在 app/nativeplugins/...，
 * 因 uni-app 会把 @nativeplugins 解析到项目 nativeplugins 目录，Vite alias 无法替代该路径）。
 */
let cached = undefined

function getNative() {
  if (cached !== undefined) return cached
  try {
    if (typeof uni === 'undefined' || !uni.requireNativePlugin) {
      cached = null
      return cached
    }
    cached = uni.requireNativePlugin('dog-detector') || null
  } catch {
    cached = null
  }
  return cached
}

function callNative(method, opts = {}) {
  return new Promise((resolve, reject) => {
    const n = getNative()
    if (!n || typeof n[method] !== 'function') {
      reject(new Error(`dog-detector: native.${method} 不可用`))
      return
    }
    n[method](opts, (res) => {
      if (!res) {
        resolve({})
        return
      }
      const code = res.code
      const ok = code === undefined || code === 0 || code === '0'
      if (!ok) {
        reject(new Error(res.errMsg || res.message || String(code)))
        return
      }
      // 原生 callOk 为 { code:0, data: ... }，业务字段在 data 上
      resolve(res.data !== undefined ? res.data : res)
    })
  })
}

export default {
  isAvailable() {
    const n = getNative()
    return !!(n && typeof n.detect === 'function')
  },
  init() {
    return callNative('init', {})
  },
  detect(opts) {
    return callNative('detect', opts || {})
  },
  release() {
    return callNative('release', {}).catch(() => {})
  }
}
