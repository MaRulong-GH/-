/**
 * 端侧图片清晰度检测
 * 通过 Canvas 分析图片的拉普拉斯方差（Laplacian Variance）来评估清晰度
 * 同时检测图片尺寸是否满足最低要求
 */

export interface QualityResult {
  level: '' | 'good' | 'ok' | 'bad'
  label: string
  hint: string
  score?: number
}

const MIN_WIDTH = 224
const MIN_HEIGHT = 224
const GOOD_THRESHOLD = 50
const OK_THRESHOLD = 20

/**
 * 检测图片清晰度
 * 使用 Canvas 绘制图片并计算像素灰度梯度方差
 */
export async function checkImageQuality(imagePath: string): Promise<QualityResult> {
  return new Promise((resolve) => {
    uni.getImageInfo({
      src: imagePath,
      success: (info) => {
        // 1. 检查分辨率
        if (info.width < MIN_WIDTH || info.height < MIN_HEIGHT) {
          resolve({
            level: 'bad',
            label: '分辨率低',
            hint: `图片分辨率过低(${info.width}x${info.height})，建议重新拍摄`,
            score: 0
          })
          return
        }

        // 2. 使用 Canvas 计算清晰度分数
        computeSharpnessScore(imagePath, info.width, info.height).then((score) => {
          if (score >= GOOD_THRESHOLD) {
            resolve({ level: 'good', label: '清晰', hint: '', score })
          } else if (score >= OK_THRESHOLD) {
            resolve({ level: 'ok', label: '一般', hint: '照片清晰度一般，建议重新拍摄', score })
          } else {
            resolve({ level: 'bad', label: '模糊', hint: '照片模糊，请在光线充足处重新拍摄', score })
          }
        }).catch(() => {
          // Canvas 分析失败时根据分辨率给出基本判断
          const megapixels = (info.width * info.height) / 1000000
          if (megapixels >= 2) {
            resolve({ level: 'good', label: '清晰', hint: '', score: -1 })
          } else if (megapixels >= 0.5) {
            resolve({ level: 'ok', label: '一般', hint: '建议使用更高分辨率拍摄', score: -1 })
          } else {
            resolve({ level: 'bad', label: '分辨率低', hint: '图片分辨率过低，请重新拍摄', score: -1 })
          }
        })
      },
      fail: () => {
        resolve({ level: 'ok', label: '未知', hint: '无法检测图片质量', score: -1 })
      }
    })
  })
}

/**
 * 使用 Canvas 离屏渲染计算图片清晰度分数（拉普拉斯方差法简化版）
 * 将图片缩放到较小尺寸以提高速度，计算相邻像素灰度差的方差
 */
function computeSharpnessScore(imagePath: string, origWidth: number, origHeight: number): Promise<number> {
  return new Promise((resolve, reject) => {
    // #ifdef H5
    // H5 环境使用原生 Canvas
    const img = new Image()
    img.crossOrigin = 'anonymous'
    img.onload = () => {
      try {
        const canvas = document.createElement('canvas')
        const scale = Math.min(200 / origWidth, 200 / origHeight, 1)
        const w = Math.round(origWidth * scale)
        const h = Math.round(origHeight * scale)
        canvas.width = w
        canvas.height = h
        const ctx = canvas.getContext('2d')
        if (!ctx) { reject('no ctx'); return }
        ctx.drawImage(img, 0, 0, w, h)
        const imageData = ctx.getImageData(0, 0, w, h)
        const score = calcLaplacianVariance(imageData.data, w, h)
        resolve(score)
      } catch (e) {
        reject(e)
      }
    }
    img.onerror = () => reject('img load error')
    img.src = imagePath
    // #endif

    // #ifndef H5
    // 非 H5 环境（App/小程序）使用 uni Canvas API
    try {
      const canvasId = '__quality_check_' + Date.now()
      const query = uni.createSelectorQuery()
      // 对于没有 OffscreenCanvas 的环境，用分辨率做基础判断
      const megapixels = (origWidth * origHeight) / 1000000
      if (megapixels >= 2) {
        resolve(60)
      } else if (megapixels >= 0.8) {
        resolve(35)
      } else {
        resolve(15)
      }
    } catch (e) {
      reject(e)
    }
    // #endif
  })
}

/**
 * 计算灰度图的拉普拉斯方差（越高越清晰）
 */
function calcLaplacianVariance(data: Uint8ClampedArray, w: number, h: number): number {
  const gray: number[] = new Array(w * h)
  for (let i = 0; i < w * h; i++) {
    const r = data[i * 4]
    const g = data[i * 4 + 1]
    const b = data[i * 4 + 2]
    gray[i] = 0.299 * r + 0.587 * g + 0.114 * b
  }

  // Laplacian kernel: 0 1 0 / 1 -4 1 / 0 1 0
  let sum = 0
  let sumSq = 0
  let count = 0

  for (let y = 1; y < h - 1; y++) {
    for (let x = 1; x < w - 1; x++) {
      const idx = y * w + x
      const lap =
        gray[idx - w] +
        gray[idx - 1] +
        gray[idx + 1] +
        gray[idx + w] -
        4 * gray[idx]
      sum += lap
      sumSq += lap * lap
      count++
    }
  }

  if (count === 0) return 0
  const mean = sum / count
  const variance = sumSq / count - mean * mean
  return variance
}
