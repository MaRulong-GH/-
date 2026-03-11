import request from './request'

export interface UserQueryParams {
  username?: string
  email?: string
  status?: number
  page?: number
  size?: number
}

export interface User {
  id: number
  username: string
  email?: string
  phone?: string
  latitude?: number
  longitude?: number
  address?: string
  status: number
  roles?: string[]
  createdAt?: string
  updatedAt?: string
}

export interface UserCreateRequest {
  username: string
  password: string
  email?: string
  phone?: string
  latitude?: number
  longitude?: number
  address?: string
  status?: number
  roleCode?: string
}

export interface UserUpdateRequest {
  email?: string
  phone?: string
  latitude?: number
  longitude?: number
  address?: string
  status?: number
  password?: string
}

export interface PageResult<T> {
  records: T[]
  total: number
  size: number
  current: number
  pages: number
}

// 分页查询用户列表
export const getUserList = (params: UserQueryParams) => {
  return request.get<PageResult<User>>('/admin/users', { params })
}

// 根据ID获取用户详情
export const getUserById = (id: number) => {
  return request.get<User>(`/admin/users/${id}`)
}

// 创建用户
export const createUser = (data: UserCreateRequest) => {
  return request.post<User>('/admin/users', data)
}

// 更新用户
export const updateUser = (id: number, data: UserUpdateRequest) => {
  return request.put<User>(`/admin/users/${id}`, data)
}

// 删除用户
export const deleteUser = (id: number) => {
  return request.delete(`/admin/users/${id}`)
}

// 更新用户角色
export const updateUserRoles = (id: number, roleCodes: string[]) => {
  return request.put(`/admin/users/${id}/roles`, roleCodes)
}

// 更新用户状态
export const updateUserStatus = (id: number, status: number) => {
  return request.put(`/admin/users/${id}/status`, null, { params: { status } })
}

