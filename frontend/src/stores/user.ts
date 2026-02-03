import { defineStore } from 'pinia'
import { ref } from 'vue'
import { login, register } from '@/api/auth'
import type { LoginRequest, RegisterRequest, UserInfo } from '@/types/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const username = ref<string | null>(localStorage.getItem('username'))
  const userInfo = ref<UserInfo | null>(null)
  const isLoggedIn = ref<boolean>(!!token.value)

  const setUser = (userToken: string, userUsername: string, info?: UserInfo) => {
    token.value = userToken
    username.value = userUsername
    userInfo.value = info || null
    isLoggedIn.value = true
    localStorage.setItem('token', userToken)
    localStorage.setItem('username', userUsername)
    if (info) {
      localStorage.setItem('userInfo', JSON.stringify(info))
    }
  }

  const logout = () => {
    token.value = null
    username.value = null
    userInfo.value = null
    isLoggedIn.value = false
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    localStorage.removeItem('userInfo')
  }

  const handleLogin = async (request: LoginRequest) => {
    try {
      const response = await login(request)
      if (response.data.token) {
        setUser(response.data.token, response.data.userInfo.username, response.data.userInfo)
        return { success: true, userInfo: response.data.userInfo }
      }
      return { success: false, message: '登录失败' }
    } catch (error: any) {
      return { success: false, message: error.message || '登录失败' }
    }
  }

  const handleRegister = async (request: RegisterRequest) => {
    try {
      const response = await register(request)
      if (response.data.token) {
        setUser(response.data.token, response.data.username)
        return { success: true }
      }
      return { success: false, message: '注册失败' }
    } catch (error: any) {
      return { success: false, message: error.message || '注册失败' }
    }
  }

  // 初始化时从localStorage恢复userInfo
  const savedUserInfo = localStorage.getItem('userInfo')
  if (savedUserInfo) {
    try {
      userInfo.value = JSON.parse(savedUserInfo)
    } catch (e) {
      // 忽略解析错误
    }
  }

  return {
    token,
    username,
    userInfo,
    isLoggedIn,
    setUser,
    logout,
    handleLogin,
    handleRegister
  }
})

