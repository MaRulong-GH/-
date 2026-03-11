import request from './request'

export interface MyProfile {
  id: number
  username: string
  email?: string
  phone?: string
  latitude?: number
  longitude?: number
  address?: string
}

export interface UpdateMyProfileRequest {
  email?: string
  phone?: string
  latitude?: number
  longitude?: number
  address?: string
  password?: string
}

export const getMyProfile = () => {
  return request.get<MyProfile>('/user/me')
}

export const updateMyProfile = (data: UpdateMyProfileRequest) => {
  return request.put<MyProfile>('/user/me', data)
}

