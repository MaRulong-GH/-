/**
 * 猫只管理 API（与 dog.ts 路径解耦）
 */
import { get, put, del } from '../utils/request'
import { uploadFile } from '../utils/request'

export interface MyCatPageResult {
  records: any[]
  total: number
  size: number
  current: number
  pages: number
}

export const getMyCats = (params?: { page?: number; size?: number }) => {
  return get<MyCatPageResult>('/user/cats', params, { showLoading: false })
}

export const getCatDetail = (id: number) => {
  return get(`/user/cats/${id}`)
}

export const updateCat = (id: number, data: Record<string, any>) => {
  return put(`/user/cats/${id}`, data)
}

export const deleteCat = (id: number) => {
  return del(`/user/cats/${id}`)
}

/** 首张图创建猫 + 首条注册 */
export const registerCatWithImage = (
  data: {
    name: string
    breed?: string
    color?: string
    gender?: string
    birthDate?: string
    description?: string
    status?: string
    latitude?: number | null
    longitude?: number | null
    address?: string
  },
  filePath: string,
  vectorType: 'FRONT' | 'SIDE' | 'NOSE' = 'FRONT'
) => {
  return uploadFile({
    url: '/registration/cat/image',
    filePath,
    formData: {
      name: data.name,
      breed: data.breed || '',
      color: data.color || '',
      gender: data.gender || '',
      birthDate: data.birthDate || '',
      description: data.description || '',
      status: data.status || 'ACTIVE',
      latitude: data.latitude ?? '',
      longitude: data.longitude ?? '',
      address: data.address || '',
      vectorType
    }
  })
}

/** 追加图片 */
export const addImageToCat = (catId: number, filePath: string, vectorType: 'FRONT' | 'SIDE' | 'NOSE') => {
  return uploadFile({
    url: `/registration/cat/${catId}/add-image`,
    filePath,
    formData: { vectorType }
  })
}

/** 与犬只相同：逐张上传，首张 /registration/cat/image，后续 add-image */
export const registerWithMultiImage = async (
  data: {
    name: string
    breed?: string
    color?: string
    gender?: string
    birthDate?: string
    description?: string
    status?: string
    latitude?: number | null
    longitude?: number | null
    address?: string
  },
  images: Array<{ filePath: string; vectorType: 'FRONT' | 'SIDE' | 'NOSE' }>
) => {
  uni.showLoading({ title: '正在上传照片...', mask: true })
  try {
    const formData: Record<string, any> = {
      name: data.name,
      breed: data.breed || '',
      color: data.color || '',
      gender: data.gender || '',
      birthDate: data.birthDate || '',
      description: data.description || '',
      status: data.status || 'ACTIVE',
      latitude: data.latitude ?? '',
      longitude: data.longitude ?? '',
      address: data.address || ''
    }

    let catId: number | null = null
    let lastResult: any = null

    for (let i = 0; i < images.length; i++) {
      const { filePath, vectorType } = images[i]
      const names: Record<string, string> = { FRONT: '正面照', SIDE: '侧面照', NOSE: '面部特写' }
      uni.showLoading({ title: `上传${names[vectorType] || vectorType} ${i + 1}/${images.length}...`, mask: true })

      if (i === 0) {
        const result = await uploadFile({
          url: '/registration/cat/image',
          filePath,
          formData: { ...formData, vectorType },
          showLoading: false
        })
        const resData = (result as any)?.data || result
        catId = resData?.catId ?? null
        lastResult = result
      } else if (catId) {
        const result = await uploadFile({
          url: `/registration/cat/${catId}/add-image`,
          filePath,
          formData: { vectorType },
          showLoading: false
        })
        lastResult = result
      }
    }
    uni.hideLoading()
    return lastResult
  } catch (error) {
    uni.hideLoading()
    throw error
  }
}
