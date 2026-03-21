import fs from 'fs'
import path from 'path'
import type { Plugin } from 'vite'
import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

/** nvue 编译器会把 export default defineComponent 错误地变成裸 defineComponent()，esbuild 需要 default 导出 */
function patchNvueCameraNativeDefaultExport(): Plugin {
  const marker = 'defineComponent({'
  const needPatch = (code: string) =>
    code.includes(marker) && !/\bexport\s+default\b/.test(code)

  const patchCode = (code: string) => {
    if (!needPatch(code)) return code
    return code.replace(
      /^(\s*import\s*\{\s*defineComponent\s*\}\s*from\s*["']vue["']\s*;\s*\n)(\s*)defineComponent\s*\(\s*\{/m,
      '$1$2export default defineComponent({'
    )
  }

  const patchFileIfNeeded = (filePath: string) => {
    if (!fs.existsSync(filePath)) return
    const raw = fs.readFileSync(filePath, 'utf8')
    const next = patchCode(raw)
    if (next !== raw) fs.writeFileSync(filePath, next, 'utf8')
  }

  return {
    name: 'patch-nvue-camera-native-default-export',
    apply: 'build',
    enforce: 'post',
    generateBundle(_options, bundle) {
      for (const chunk of Object.values(bundle)) {
        if (chunk.type === 'asset' && typeof chunk.source === 'string' && needPatch(chunk.source)) {
          chunk.source = patchCode(chunk.source)
        }
        if (chunk.type === 'chunk' && typeof chunk.code === 'string' && needPatch(chunk.code)) {
          chunk.code = patchCode(chunk.code)
        }
      }
    },
    writeBundle() {
      const outDir = process.env.UNI_OUTPUT_DIR
      if (!outDir) return
      patchFileIfNeeded(path.join(outDir, '.nvue/pages/dog/camera-native.js'))
    }
  }
}

export default defineConfig({
  plugins: [uni(), patchNvueCameraNativeDefaultExport()],
  server: {
    port: 5175,
    proxy: {
      '/api': {
        target: 'http://localhost:8080',
        changeOrigin: true
      },
      '/ai': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
