/**
 * 犬只管理API
 * 接口路径根据后端 UserDogController 和 RegistrationController 定义
 */
import { get, post, put, del } from '../utils/request'
import { uploadFile } from '../utils/request'

// 分页结果类型（与后端 Page 一致）
export interface MyDogPageResult {
  records: any[]
  total: number
  size: number
  current: number
  pages: number
}

// 获取我的犬只列表（分页）- 对应后端 UserDogController GET /user/dogs?page=&size=
export const getMyDogs = (params?: { page?: number; size?: number }) => {
  return get<MyDogPageResult>('/user/dogs', params, { showLoading: false })
}

// 获取犬只详情 - 需要在后端添加对应接口
export const getDogDetail = (id: number) => {
  return get(`/user/dogs/${id}`)
}

// 创建犬只（通过注册接口一起创建）
export const createDog = (data: {
  name: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
}) => {
  return post('/user/dogs', data)
}

// 更新犬只
export const updateDog = (id: number, data: any) => {
  return put(`/user/dogs/${id}`, data)
}

// 删除犬只 - 对应后端 UserDogController DELETE /user/dogs/{dogId}
export const deleteDog = (id: number) => {
  return del(`/user/dogs/${id}`)
}

// 图片注册 - 对应后端 RegistrationController /registration/dog/image
// vectorType: NOSE(鼻纹/正面照) 或 BODY(全身照)
export const registerWithImage = (data: {
  name: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
  status?: string
}, filePath: string, vectorType: 'NOSE' | 'BODY' = 'BODY') => {
  return uploadFile({
    url: '/registration/dog/image',
    filePath,
    formData: {
      name: data.name,
      breed: data.breed || '',
      color: data.color || '',
      gender: data.gender || '',
      birthDate: data.birthDate || '',
      description: data.description || '',
      status: data.status || 'ACTIVE',
      vectorType: vectorType
    }
  })
}

// 多图注册 - 一次请求提交所有图片，后端创建一条 Dog + 多条 Registration
// images: [{filePath, vectorType}] - vectorType: FRONT(正面照), SIDE(侧面照), NOSE(鼻纹照)
export const registerWithMultiImage = async (data: {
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
}, images: Array<{ filePath: string; vectorType: 'FRONT' | 'SIDE' | 'NOSE' }>) => {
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
      address: data.address || '',
    }

    // uni.uploadFile 只支持单文件上传，所以需要逐张上传再用 multi-image 接口
    // 先把每张图上传到临时路径，收集 filePaths 后一次性提交
    // 但 uni.uploadFile 不支持多文件字段，因此改用逐张上传 + 后端 multi-image 接口方案：
    // 第一张用 multi-image，后续追加到同一 dog

    // 方案：依然逐张上传，但第一张创建 Dog，后续张用 dogId 追加 Registration
    let dogId: number | null = null
    let lastResult: any = null

    for (let i = 0; i < images.length; i++) {
      const { filePath, vectorType } = images[i]
      const vectorTypeNames: Record<string, string> = { 'FRONT': '正面照', 'SIDE': '侧面照', 'NOSE': '鼻纹照' }
      uni.showLoading({ title: `上传${vectorTypeNames[vectorType] || vectorType} ${i + 1}/${images.length}...`, mask: true })

      if (i === 0) {
        // 第一张：创建 Dog + 第一条 Registration
        const result = await uploadFile({
          url: '/registration/dog/image',
          filePath,
          formData: { ...formData, vectorType },
          showLoading: false
        })
        const resData = result?.data || result
        dogId = resData?.dogId ?? null
        lastResult = result
      } else if (dogId) {
        // 后续张：追加 Registration 到已有 Dog
        const result = await uploadFile({
          url: `/registration/dog/${dogId}/add-image`,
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

// 视频注册 - 对应后端 RegistrationController /registration/dog/video
export const registerWithVideo = (data: {
  name: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
}, filePath: string, frameCount: number = 10) => {
  return uploadFile({
    url: '/registration/dog/video',
    filePath,
    formData: {
      name: data.name,
      breed: data.breed || '',
      color: data.color || '',
      gender: data.gender || '',
      birthDate: data.birthDate || '',
      description: data.description || '',
      frameCount: frameCount.toString()
    }
  })
}
