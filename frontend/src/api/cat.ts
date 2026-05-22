import request from './request'
import type { PageResult } from './user'

export interface MyCat {
  id: number
  name?: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
  status?: string
  imagePath?: string
  imagePaths?: string[]
  createdAt?: string
  updatedAt?: string
}

export interface MyCatQueryParams {
  page?: number
  size?: number
}

export const getMyCats = (params: MyCatQueryParams) => {
  return request.get<PageResult<MyCat>>('/user/cats', { params })
}

export const deleteMyCat = (catId: number) => {
  return request.delete(`/user/cats/${catId}`)
}

export interface CatRegistrationRequest {
  name?: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
  status?: string
  latitude?: number | null
  longitude?: number | null
  address?: string
}

export interface CatRegistrationResponse {
  registrationId: number
  catId: number
  catName: string
  registrationType: string
  status: string
  vectorId: string
  featureDim: number
  processingTime: number
  createdAt: string
}

export const registerCatWithImage = (data: FormData) => {
  return request.post<CatRegistrationResponse>('/registration/cat/image', data, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
