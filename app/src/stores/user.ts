import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

interface UserInfo {
  userId: number
  username: string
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

  // 登出
  function logout() {
    token.value = ''
    userInfo.value = null
    
    uni.removeStorageSync('token')
    uni.removeStorageSync('userInfo')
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
    logout,
    updateUserInfo
  }
})
