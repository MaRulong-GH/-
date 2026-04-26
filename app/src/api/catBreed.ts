import { get } from '../utils/request'

export interface CatBreed {
  id: number
  name: string
  alias?: string
  description?: string
}

export const searchCatBreeds = (keyword: string = '', limit: number = 50) => {
  return get<CatBreed[]>('/cat-breeds/search', { keyword, limit }, { showLoading: false, showError: false })
}
