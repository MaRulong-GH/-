import request from './request'

export interface CatRegistrationRequest {
  name?: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
  status?: string
  latitude?: number | null
  longitude?: number | null
  address?: string
}

export interface CatRegistrationResponse {
  registrationId: number
  catId: number
  catName: string
  registrationType: string
  status: string
  vectorId: string
  featureDim: number
  processingTime: number
  createdAt: string
}

export const registerCatWithImage = (data: FormData) => {
  return request.post<CatRegistrationResponse>('/registration/cat/image', data, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
