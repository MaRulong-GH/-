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

// 注册犬只（多图）：一只狗多张照片，vectorTypes 与 files 顺序对应
export const registerDogWithMultiImages = (params: {
  name: string
  breed?: string
  color?: string
  gender?: string
  status?: string
  birthDate?: string
  description?: string
  latitude?: number | null
  longitude?: number | null
  address?: string
  files: File[]
  vectorTypes: string[]  // 'FRONT' | 'SIDE' | 'NOSE'
}) => {
  const formData = new FormData()
  formData.append('name', params.name)
  formData.append('breed', params.breed ?? '')
  formData.append('color', params.color ?? '')
  formData.append('gender', params.gender ?? 'UNKNOWN')
  formData.append('status', params.status ?? 'ACTIVE')
  formData.append('birthDate', params.birthDate ?? '')
  formData.append('description', params.description ?? '')
  if (params.latitude != null) formData.append('latitude', String(params.latitude))
  if (params.longitude != null) formData.append('longitude', String(params.longitude))
  if (params.address) formData.append('address', params.address)
  params.files.forEach((f) => formData.append('files', f))
  params.vectorTypes.forEach((v) => formData.append('vectorTypes', v))
  return request.post<RegistrationResponse>('/registration/dog/multi-image', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 注册猫只（多图）：与犬只多图注册一致
export const registerCatWithMultiImages = (params: {
  name: string
  breed?: string
  color?: string
  gender?: string
  status?: string
  birthDate?: string
  description?: string
  latitude?: number | null
  longitude?: number | null
  address?: string
  files: File[]
  vectorTypes: string[]  // 'FRONT' | 'SIDE' | 'NOSE'
}) => {
  const formData = new FormData()
  formData.append('name', params.name)
  formData.append('breed', params.breed ?? '')
  formData.append('color', params.color ?? '')
  formData.append('gender', params.gender ?? 'UNKNOWN')
  formData.append('status', params.status ?? 'ACTIVE')
  formData.append('birthDate', params.birthDate ?? '')
  formData.append('description', params.description ?? '')
  if (params.latitude != null) formData.append('latitude', String(params.latitude))
  if (params.longitude != null) formData.append('longitude', String(params.longitude))
  if (params.address) formData.append('address', params.address)
  params.files.forEach((f) => formData.append('files', f))
  params.vectorTypes.forEach((v) => formData.append('vectorTypes', v))
  return request.post<RegistrationResponse>('/registration/cat/multi-image', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

