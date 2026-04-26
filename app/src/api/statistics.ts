import { get } from '../utils/request'

export interface StatisticsOverview {
  totalUsers: number
  totalDogs: number
  totalCats?: number
  totalRegistrations: number
  totalSearchRecords: number
  todaySearchRecords: number
  totalMatchCount: number
}

export const getStatisticsOverview = () => {
  return get<StatisticsOverview>('/statistics/overview', {}, { showLoading: false, showError: false })
}

