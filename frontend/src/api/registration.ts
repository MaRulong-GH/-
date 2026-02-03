import request from './request'

export interface DogRegistrationRequest {
  name?: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
  registrationType: 'IMAGE' | 'VIDEO' | 'MULTI_IMAGE'
  file: File
}

export interface RegistrationResponse {
  registrationId: number
  dogId: number
  dogName: string
  registrationType: string
  status: string
  vectorId: string
  featureDim: number
  processingTime: number
  createdAt: string
}

// 注册犬只（图片）
export const registerDogWithImage = (data: FormData) => {
  return request.post<RegistrationResponse>('/registration/dog/image', data, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 注册犬只（视频）
export const registerDogWithVideo = (data: FormData) => {
  return request.post<RegistrationResponse>('/registration/dog/video', data, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 注册犬只（多图）
export const registerDogWithMultiImages = (data: FormData) => {
  return request.post<RegistrationResponse>('/registration/dog/multi-image', data, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

