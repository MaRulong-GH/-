import { get } from '../utils/request'

export interface DogBreed {
  id: number
  name: string
  alias?: string
  description?: string
}

export const searchDogBreeds = (keyword: string = '', limit: number = 50) => {
  return get<DogBreed[]>('/dog-breeds/search', { keyword, limit }, { showLoading: false, showError: false })
}
