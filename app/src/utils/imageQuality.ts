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
const ANALYSIS_SIZE = 200

/**
 * 检测图片清晰度
 * 使用 Canvas 绘制图片并计算像素灰度梯度方差
 */
export async function checkImageQuality(
  imagePath: string,
  canvasId = 'imageQualityCanvas',
  componentInstance?: unknown
): Promise<QualityResult> {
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
        computeSharpnessScore(
          imagePath,
          info.width,
          info.height,
          canvasId,
          componentInstance
        ).then((score) => {
          if (score >= GOOD_THRESHOLD) {
            resolve({ level: 'good', label: '清晰', hint: '', score })
          } else if (score >= OK_THRESHOLD) {
            resolve({ level: 'ok', label: '一般', hint: '照片清晰度一般，建议重新拍摄', score })
          } else {
            resolve({ level: 'bad', label: '模糊', hint: '照片模糊，请在光线充足处重新拍摄', score })
          }
        }).catch((error) => {
          // 分辨率检查已经通过时，分析能力异常不应被误报为“图片模糊”。
          // 保留人工确认提示并允许继续注册，避免不同运行端产生相反结果。
          console.warn('[imageQuality] 像素清晰度分析失败，跳过模糊拦截:', error)
          resolve({
            level: 'ok',
            label: '待确认',
            hint: '无法自动检测清晰度，请确认照片主体清晰',
            score: -1
          })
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
function computeSharpnessScore(
  imagePath: string,
  origWidth: number,
  origHeight: number,
  canvasId: string,
  componentInstance?: unknown
): Promise<number> {
  return new Promise((resolve, reject) => {
    let settled = false
    let timeout: ReturnType<typeof setTimeout> | undefined
    const finishResolve = (score: number) => {
      if (settled) return
      settled = true
      if (timeout) clearTimeout(timeout)
      resolve(score)
    }
    const finishReject = (error: unknown) => {
      if (settled) return
      settled = true
      if (timeout) clearTimeout(timeout)
      reject(error)
    }
    timeout = setTimeout(() => finishReject('canvas analysis timeout'), 4000)

    // #ifdef H5
    // H5 环境使用原生 Canvas
    const img = new Image()
    img.crossOrigin = 'anonymous'
    img.onload = () => {
      try {
        const canvas = document.createElement('canvas')
        const scale = Math.min(ANALYSIS_SIZE / origWidth, ANALYSIS_SIZE / origHeight, 1)
        const w = Math.max(3, Math.round(origWidth * scale))
        const h = Math.max(3, Math.round(origHeight * scale))
        canvas.width = w
        canvas.height = h
        const ctx = canvas.getContext('2d')
        if (!ctx) { finishReject('no canvas context'); return }
        ctx.drawImage(img, 0, 0, w, h)
        const imageData = ctx.getImageData(0, 0, w, h)
        const score = calcLaplacianVariance(imageData.data, w, h)
        finishResolve(score)
      } catch (e) {
        finishReject(e)
      }
    }
    img.onerror = () => finishReject('image load error')
    img.src = imagePath
    // #endif

    // #ifndef H5
    // App/小程序使用页面中的离屏 Canvas，执行与 H5 相同的像素级算法。
    try {
      const scale = Math.min(ANALYSIS_SIZE / origWidth, ANALYSIS_SIZE / origHeight, 1)
      const w = Math.max(3, Math.round(origWidth * scale))
      const h = Math.max(3, Math.round(origHeight * scale))
      const context = uni.createCanvasContext(canvasId, componentInstance)
      if (!context) {
        finishReject('no uni canvas context')
        return
      }

      context.clearRect(0, 0, ANALYSIS_SIZE, ANALYSIS_SIZE)
      context.drawImage(imagePath, 0, 0, w, h)
      context.draw(false, () => {
        uni.canvasGetImageData(
          {
            canvasId,
            x: 0,
            y: 0,
            width: w,
            height: h,
            success: (result) => {
              try {
                const pixels = result.data instanceof Uint8ClampedArray
                  ? result.data
                  : new Uint8ClampedArray(result.data)
                finishResolve(calcLaplacianVariance(pixels, w, h))
              } catch (error) {
                finishReject(error)
              }
            },
            fail: finishReject
          },
          componentInstance
        )
      })
    } catch (e) {
      finishReject(e)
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
