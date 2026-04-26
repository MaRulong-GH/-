import request from './request'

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

export interface StatisticsOverview {
  totalUsers: number
  totalDogs: number
  totalCats?: number
  totalRegistrations: number
  totalSearchRecords: number
  todaySearchRecords: number
  totalMatchCount: number
  latestRecords: SearchRecordItem[]
}

export const getStatisticsOverview = () => {
  return request.get<StatisticsOverview>('/admin/statistics/overview')
}

