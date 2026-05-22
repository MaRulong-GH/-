import request from './request'
import type { PageResult } from './user'

export interface AdminDog {
  id: number
  name?: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  address?: string
  status?: string
  createdAt?: string
  updatedAt?: string
  ownerId?: number
  ownerUsername?: string
  ownerPhone?: string
  imagePath?: string
  imagePaths?: string[]
}

export interface DogQueryParams {
  name?: string
  ownerUsername?: string
  status?: string
  page?: number
  size?: number
}

// 分页查询犬只列表（管理员）
export const getAdminDogList = (params: DogQueryParams) => {
  return request.get<PageResult<AdminDog>>('/admin/dogs', { params })
}

