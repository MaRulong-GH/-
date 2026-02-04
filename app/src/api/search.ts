/**
 * 搜索相关API
 * 接口路径根据后端 SearchController 定义
 */
import { uploadFile } from '../utils/request'

// 图片搜索寻找主人 - 对应后端 SearchController /search/dog/image
export const searchByImage = (filePath: string, topK: number = 10) => {
  return uploadFile({
    url: '/search/dog/image',
    filePath,
    formData: { topK: topK.toString() }
  })
}
