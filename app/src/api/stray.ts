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

/** 与 StrayDogItem 字段一致，用于流浪猫列表 */
export type StrayCatItem = StrayDogItem

export interface StrayDogPage {
  records: StrayDogItem[]
  total: number
  size: number
  current: number
}

export interface StrayCatPage {
  records: StrayCatItem[]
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

export const getStrayCatsPage = (params: { page?: number; size?: number; keyword?: string; latitude?: number; longitude?: number }) => {
  return get<StrayCatPage>('/stray-cats/page', params, { showLoading: false })
}

export const getNearbyStrayCats = (params: { latitude: number; longitude: number; radiusKm?: number; limit?: number }) => {
  return get<StrayCatItem[]>('/stray-cats/nearby', params, { showLoading: false })
}
