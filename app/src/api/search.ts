/**
 * 搜索相关API
 * 接口路径根据后端 SearchController 定义
 */
import { uploadFile, get } from '../utils/request'

// 图片搜索寻找主人 - 对应后端 SearchController /search/dog/image
export const searchByImage = (filePath: string, topK: number = 10, latitude?: number, longitude?: number, address?: string) => {
  const formData: Record<string, any> = { topK: topK.toString() }
  if (latitude != null) formData.latitude = latitude.toString()
  if (longitude != null) formData.longitude = longitude.toString()
  if (address) formData.address = address
  return uploadFile({
    url: '/search/dog/image',
    filePath,
    formData
  })
}

/** 猫寻主 - 对应 /search/cat/image */
export const searchCatByImage = (filePath: string, topK: number = 10, latitude?: number, longitude?: number, address?: string) => {
  const formData: Record<string, any> = { topK: topK.toString() }
  if (latitude != null) formData.latitude = latitude.toString()
  if (longitude != null) formData.longitude = longitude.toString()
  if (address) formData.address = address
  return uploadFile({
    url: '/search/cat/image',
    filePath,
    formData
  })
}

export interface SearchRecordItem {
  id: number
  searchImagePath?: string
  resultCount: number
  topSimilarity?: number
  matchedDogId?: number
  matchedDogName?: string
  matchedDogImage?: string
  matchedOwnerName?: string
  searchType: string
  status: string
  createdAt: string
}

export const getLatestSearchRecords = (limit = 5) => {
  return get<SearchRecordItem[]>('/search/records/latest', { limit }, { showLoading: false, showError: false })
}
