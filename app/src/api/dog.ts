/**
 * 犬只管理API
 * 接口路径根据后端 UserDogController 和 RegistrationController 定义
 */
import { get, post, put, del } from '../utils/request'
import { uploadFile } from '../utils/request'

// 获取我的犬只列表 - 对应后端 UserDogController /user/dogs
export const getMyDogs = () => {
  return get('/user/dogs')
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
      vectorType: vectorType
    }
  })
}

// 多图注册 - 循环调用单图注册接口
// images: [{filePath, vectorType}] - vectorType: NOSE(鼻纹/正面照) 或 BODY(全身照)
export const registerWithMultiImage = async (data: {
  name: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
}, images: Array<{ filePath: string; vectorType: 'NOSE' | 'BODY' }>) => {
  // 手动控制 loading，避免多次显示
  uni.showLoading({ title: '正在上传照片...', mask: true })
  
  try {
    const results = []
    const vectorTypeNames: Record<string, string> = {
      'NOSE': '正面照（鼻纹）',
      'BODY': '全身照'
    }
    
    // 循环调用单图注册接口
    for (let i = 0; i < images.length; i++) {
      const { filePath, vectorType } = images[i]
      const typeName = vectorTypeNames[vectorType] || vectorType
      uni.showLoading({ title: `上传${typeName} ${i + 1}/${images.length}...`, mask: true })
      
      // 调用单图注册接口
      const result = await uploadFile({
        url: '/registration/dog/image',
        filePath,
        formData: {
          name: data.name,
          breed: data.breed || '',
          color: data.color || '',
          gender: data.gender || '',
          birthDate: data.birthDate || '',
          description: data.description || '',
          vectorType: vectorType
        },
        showLoading: false
      })
      results.push(result)
    }
    
    uni.hideLoading()
    return results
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
