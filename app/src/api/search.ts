/**
 * 搜索相关API
 */
import { uploadFile } from '../utils/request'

// 图片搜索
export const searchByImage = (filePath: string, topK: number = 10) => {
  return uploadFile({
    url: '/search/image',
    filePath,
    formData: { topK: topK.toString() }
  })
}
