import { get } from '../utils/request'

export interface StrayDogItem {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  description?: string
  latitude?: number
  longitude?: number
  address?: string
  status?: string
  imagePath?: string
  createdAt?: string
  distance?: number
}

export interface StrayDogPage {
  records: StrayDogItem[]
  total: number
  size: number
  current: number
}

export const getStrayDogsPage = (params: { page?: number; size?: number; keyword?: string; latitude?: number; longitude?: number }) => {
  return get<StrayDogPage>('/stray-dogs/page', params, { showLoading: false })
}

export const getNearbyStrayDogs = (params: { latitude: number; longitude: number; radiusKm?: number; limit?: number }) => {
  return get<StrayDogItem[]>('/stray-dogs/nearby', params, { showLoading: false })
}
