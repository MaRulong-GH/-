import request from './request'

export interface FindOwnerResult {
  dogId: number
  dogName?: string
  breed?: string
  color?: string
  status?: string
  dogImagePath?: string
  similarity: number
  ownerId?: number
  ownerName?: string
  ownerPhone?: string
  ownerEmail?: string
}

export interface FindOwnerResponse {
  results: FindOwnerResult[]
  count: number
}

// 路人上传狗狗图片，查找主人
export const searchDogByImage = (file: File) => {
  const formData = new FormData()
  formData.append('file', file)
  return request.post<FindOwnerResponse>('/search/dog/image', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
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
  return request.get<SearchRecordItem[]>('/search/records/latest', { params: { limit } })
}
