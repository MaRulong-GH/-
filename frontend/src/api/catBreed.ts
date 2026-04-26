import request from './request'

export interface CatBreed {
  id?: number
  name: string
  alias?: string
  description?: string
  createdAt?: string
  updatedAt?: string
}

export interface PageResult<T> {
  records: T[]
  total: number
  current: number
  size: number
}

export const fetchCatBreedsPage = (params: { keyword?: string; page?: number; size?: number }) => {
  return request.get<PageResult<CatBreed>>('/admin/cat-breeds/page', { params })
}

export const fetchAllCatBreeds = () => {
  return request.get<CatBreed[]>('/admin/cat-breeds/list')
}

export const createCatBreed = (data: CatBreed) => {
  return request.post<CatBreed>('/admin/cat-breeds', data)
}

export const updateCatBreed = (id: number, data: CatBreed) => {
  return request.put<CatBreed>(`/admin/cat-breeds/${id}`, data)
}

export const deleteCatBreed = (id: number) => {
  return request.delete<void>(`/admin/cat-breeds/${id}`)
}
