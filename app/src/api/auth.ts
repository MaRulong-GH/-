/**
 * 认证相关API
 */
import { post } from '../utils/request'

// 登录
export const login = (data: { username: string; password: string }) => {
  return post('/auth/login', data)
}

// 发送重置密码验证码（通过注册手机号）
export const sendResetCode = (phone: string) => {
  return post('/auth/password/reset-code', { phone })
}

// 重置密码
export const resetPassword = (data: { phone: string; code: string; newPassword: string }) => {
  return post('/auth/password/reset', data)
}

// 注册
export const register = (data: {
  username: string
  nickname?: string
  password: string
  email?: string
  phone: string
  latitude?: number
  longitude?: number
  address?: string
}) => {
  return post('/auth/register', data)
}

// 退出登录
export const logout = () => {
  return post('/auth/logout')
}
