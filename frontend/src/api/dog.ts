import request from './request'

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
  createdAt?: string
  updatedAt?: string
}

export const getMyDogs = () => {
  return request.get<MyDog[]>('/user/dogs')
}

export const deleteMyDog = (dogId: number) => {
  return request.delete(`/user/dogs/${dogId}`)
}

