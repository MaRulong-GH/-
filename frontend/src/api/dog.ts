import request from './request'
import type { PageResult } from './user'

export interface MyDog {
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

export interface MyDogQueryParams {
  page?: number
  size?: number
}

export const getMyDogs = (params: MyDogQueryParams) => {
  return request.get<PageResult<MyDog>>('/user/dogs', { params })
}

export const deleteMyDog = (dogId: number) => {
  return request.delete(`/user/dogs/${dogId}`)
}

