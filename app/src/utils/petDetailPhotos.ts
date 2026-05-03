/**
 * 详情页展示用：从 imagePaths + 单张 imagePath 归一化注册照相对路径（去重、保序）。
 */
export function collectRegistrationPhotoPaths(
  imagePaths: unknown,
  imagePath?: string | null
): string[] {
  const seen = new Set<string>()
  const out: string[] = []
  if (Array.isArray(imagePaths)) {
    for (const p of imagePaths) {
      if (typeof p !== 'string') continue
      const t = p.trim()
      if (!t || seen.has(t)) continue
      seen.add(t)
      out.push(t)
    }
  }
  if (!out.length && imagePath != null && String(imagePath).trim()) {
    const t = String(imagePath).trim()
    if (!seen.has(t)) out.push(t)
  }
  return out
}

/**
 * 点击注册照时用系统预览（可缩放、滑动查看多张）。
 * @param resolveUrl 将相对路径转为可访问的完整 URL（如 getImageUrl）
 */
export function previewRegistrationPhotos(
  relPaths: string[],
  currentIndex: number,
  resolveUrl: (rel: string) => string
): void {
  if (!relPaths?.length) return
  const urls = relPaths.map((p) => resolveUrl(p)).filter((u) => !!String(u).trim())
  if (!urls.length) return
  const i = Math.min(Math.max(0, currentIndex), urls.length - 1)
  uni.previewImage({
    urls,
    current: i
  })
}
