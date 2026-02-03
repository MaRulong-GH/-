import request from './request'

// 测试特征提取
export const testExtractFeatures = (file: File) => {
  const formData = new FormData()
  formData.append('file', file)
  
  return request.post('/admin/ai/test/extract', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

