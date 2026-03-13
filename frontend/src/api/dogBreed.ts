import request from './request'

export interface DogBreed {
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

export const fetchDogBreedsPage = (params: { keyword?: string; page?: number; size?: number }) => {
  return request.get<PageResult<DogBreed>>('/admin/dog-breeds/page', { params })
}

export const fetchAllDogBreeds = () => {
  return request.get<DogBreed[]>('/admin/dog-breeds/list')
}

export const createDogBreed = (data: DogBreed) => {
  return request.post<DogBreed>('/admin/dog-breeds', data)
}

export const updateDogBreed = (id: number, data: DogBreed) => {
  return request.put<DogBreed>(`/admin/dog-breeds/${id}`, data)
}

export const deleteDogBreed = (id: number) => {
  return request.delete<void>(`/admin/dog-breeds/${id}`)
}

