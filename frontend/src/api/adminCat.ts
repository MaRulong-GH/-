import request from './request'
import type { PageResult } from './user'

export interface AdminCat {
  id: number
  name?: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
  latitude?: number
  longitude?: number
  address?: string
  status?: string
  registrationType?: string
  createdAt?: string
  updatedAt?: string
  ownerId?: number
  ownerUsername?: string
  ownerPhone?: string
  imagePath?: string
  imagePaths?: string[]
}

export interface CatQueryParams {
  name?: string
  ownerUsername?: string
  status?: string
  page?: number
  size?: number
}

export const getAdminCatList = (params: CatQueryParams) => {
  return request.get<PageResult<AdminCat>>('/admin/cats', { params })
}
