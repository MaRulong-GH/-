/**
 * 用户相关API
 * 接口路径根据后端 UserSelfController 定义
 */
import { get, put } from '../utils/request'

// 获取当前用户信息
export const getUserInfo = () => {
  return get('/user/me')
}

// 更新当前用户信息
export const updateUserInfo = (data: {
  email?: string
  phone?: string
  latitude?: number
  longitude?: number
  address?: string
}) => {
  return put('/user/me', data)
}

// 修改密码
export const changePassword = (data: {
  oldPassword: string
  newPassword: string
}) => {
  return put('/user/me/password', data)
}
