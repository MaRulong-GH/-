import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'
import type { Plugin } from 'vite'
import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

const appRoot = path.dirname(fileURLToPath(import.meta.url))

/** 原生插件 dog-detector：支持在 app 下，或仓库根目录 dog-detector/（仅 Vite/TS 路径；运行时代码仍以 app/nativeplugins 为准） */
function resolveNativePluginsAliasRoot(): string {
  const envRoot = process.env.VITE_NATIVE_PLUGINS_ROOT || process.env.UNI_NATIVE_PLUGINS_ROOT
  if (envRoot && fs.existsSync(path.resolve(envRoot))) {
    return path.resolve(envRoot)
  }
  const repoDog = path.join(appRoot, '..', 'dog-detector')
  // 仅当仓库根存在 JS 桥接时才把 @nativeplugins 指到上级目录（仅有 package.json / android 不够，否则会 ENOENT）
  if (fs.existsSync(path.join(repoDog, 'js', 'dog-detector.js'))) {
    return path.join(appRoot, '..')
  }
  return path.join(appRoot, 'nativeplugins')
}

/** nvue 编译器会把 export default defineComponent(...) 变成裸 defineComponent(...)，补回 export default */
function patchNvueCameraNativeDefaultExport(): Plugin {
  const needPatch = (code: string) =>
    code.includes('defineComponent(') && !/\bexport\s+default\b/.test(code)

  const patchCode = (code: string) => {
    if (!needPatch(code)) return code
    return code.replace(
      /^(\s*)defineComponent\s*\(\s*\{/m,
      '$1export default defineComponent({'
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
  resolve: {
    alias: {
      // @nativeplugins/dog-detector/... → 仓库根 dog-detector/ 或 app/nativeplugins/
      '@nativeplugins': resolveNativePluginsAliasRoot()
    }
  },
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
