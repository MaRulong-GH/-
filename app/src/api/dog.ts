/**
 * 犬只管理API
 */
import { get, post, put, del } from '../utils/request'
import { uploadFile } from '../utils/request'

// 获取我的犬只列表
export const getMyDogs = () => {
  return get('/dogs/my')
}

// 获取犬只详情
export const getDogDetail = (id: number) => {
  return get(`/dogs/${id}`)
}

// 创建犬只
export const createDog = (data: {
  name: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
}) => {
  return post('/dogs', data)
}

// 更新犬只
export const updateDog = (id: number, data: any) => {
  return put(`/dogs/${id}`, data)
}

// 删除犬只
export const deleteDog = (id: number) => {
  return del(`/dogs/${id}`)
}

// 图片注册
export const registerWithImage = (dogId: number, filePath: string) => {
  return uploadFile({
    url: '/registration/image',
    filePath,
    formData: { dogId: dogId.toString() }
  })
}

// 多图注册
export const registerWithMultiImage = (dogId: number, filePaths: string[]) => {
  // 多图需要逐个上传
  const promises = filePaths.map(filePath => 
    uploadFile({
      url: '/registration/multi-image',
      filePath,
      formData: { dogId: dogId.toString() }
    })
  )
  return Promise.all(promises)
}

// 视频注册
export const registerWithVideo = (dogId: number, filePath: string, frameCount: number = 10) => {
  return uploadFile({
    url: '/registration/video',
    filePath,
    formData: { 
      dogId: dogId.toString(),
      frameCount: frameCount.toString()
    }
  })
}
