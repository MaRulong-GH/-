/**
 * 认证相关API
 */
import { post } from '../utils/request'

// 登录
export const login = (data: { username: string; password: string }) => {
  return post('/auth/login', data)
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
