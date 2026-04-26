/**
 * 原生插件 cat-detector 的 JS 桥（与 dog-detector 对称，须配置 manifest + android 下 AAR）。
 */
let cached = undefined

function getNative() {
  if (cached !== undefined) return cached
  try {
    if (typeof uni === 'undefined' || !uni.requireNativePlugin) {
      cached = null
      return cached
    }
    cached = uni.requireNativePlugin('cat-detector') || null
  } catch {
    cached = null
  }
  return cached
}

function callNative(method, opts = {}) {
  return new Promise((resolve, reject) => {
    const n = getNative()
    if (!n || typeof n[method] !== 'function') {
      reject(new Error(`cat-detector: native.${method} 不可用`))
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
