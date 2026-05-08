import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

interface UserInfo {
  userId: number
  username: string
  nickname?: string
  email?: string
  phone?: string
  role: string
  roles?: string[]
}

export const useUserStore = defineStore('user', () => {
  const token = ref<string>('')
  const userInfo = ref<UserInfo | null>(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => {
    if (!userInfo.value) return false
    return userInfo.value.role === 'ADMIN' || userInfo.value.roles?.includes('ADMIN')
  })

  // 从本地存储初始化
  function initFromStorage() {
    const savedToken = uni.getStorageSync('token')
    const savedUser = uni.getStorageSync('userInfo')
    
    if (savedToken) {
      token.value = savedToken
    }
    if (savedUser) {
      try {
        userInfo.value = JSON.parse(savedUser)
      } catch (e) {
        console.error('解析用户信息失败', e)
      }
    }
  }

  // 设置登录信息
  function setLoginInfo(newToken: string, newUserInfo: UserInfo) {
    token.value = newToken
    userInfo.value = newUserInfo
    
    uni.setStorageSync('token', newToken)
    uni.setStorageSync('userInfo', JSON.stringify(newUserInfo))
  }

  /** 仅清除登录态（token + 用户信息），不整库 clearStorage，供 401 / token 过期 等场景调用 */
  function clearLoginState() {
    token.value = ''
    userInfo.value = null
    try {
      uni.removeStorageSync('token')
      uni.removeStorageSync('userInfo')
    } catch (e) {
      console.warn('清除登录存储失败', e)
    }
  }

  // 登出 - 清除所有缓存数据
  function logout() {
    token.value = ''
    userInfo.value = null
    
    // 清除所有存储的数据
    try {
      uni.clearStorageSync()
      console.log('已清除所有缓存数据')
    } catch (e) {
      // 如果 clearStorageSync 失败，逐个清除
      console.warn('clearStorageSync 失败，尝试逐个清除:', e)
      uni.removeStorageSync('token')
      uni.removeStorageSync('userInfo')
      // 清除其他可能的缓存
      const keys = ['dogs', 'searchHistory', 'selectedImage', 'formData']
      keys.forEach(key => {
        try {
          uni.removeStorageSync(key)
        } catch (err) {
          // 忽略单个key清除失败
        }
      })
    }
  }

  // 更新用户信息
  function updateUserInfo(info: Partial<UserInfo>) {
    if (userInfo.value) {
      userInfo.value = { ...userInfo.value, ...info }
      uni.setStorageSync('userInfo', JSON.stringify(userInfo.value))
    }
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    initFromStorage,
    setLoginInfo,
    clearLoginState,
    logout,
    updateUserInfo
  }
})
