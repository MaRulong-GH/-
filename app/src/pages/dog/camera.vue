<template>
  <view class="camera-page">
    <!-- ========== 实时取景 + 轮廓引导 + 智能抓拍 ========== -->
    <view v-if="!capturedImage" class="camera-stage">
      <view
        id="cameraBox"
        class="camera-box"
        :prop="cameraCmd"
        :change:prop="cam.onCmd"
      />

      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="tb-back" @click="goBack">
          <text class="tb-x">✕</text>
        </view>
        <text class="tb-title">{{ modeLabel }}</text>
        <view class="tb-spacer" />
      </view>

      <!-- 模式标签 -->
      <view class="mode-pill">
        <text class="pill-text">{{ modeLabel }}</text>
      </view>

      <!-- 智能检测状态提示 -->
      <view class="detect-status" :class="detectStatusClass">
        <text class="detect-text">{{ detectStatusText }}</text>
      </view>

      <!-- 抓拍进度条 -->
      <view class="capture-progress-wrap" v-if="stableProgress > 0">
        <view class="capture-progress-bar" :style="{ width: stableProgress + '%' }" />
      </view>

      <!-- 提示文字 -->
      <view class="hint-bar">
        <text class="hint-text">{{ hintText }}</text>
      </view>

      <!-- 底部控制栏 -->
      <view class="ctrl-bar">
        <view class="ctrl-side" @click="chooseFromAlbum">
          <text class="ctrl-label">相册</text>
        </view>
        <view class="shutter" @click="doCapture">
          <view class="shutter-inner" />
        </view>
        <view class="ctrl-side" @click="doSwitch">
          <text class="ctrl-label">切换</text>
        </view>
      </view>
    </view>

    <!-- ========== 拍照预览 ========== -->
    <view v-if="capturedImage" class="preview-stage">
      <image :src="capturedImage" mode="aspectFit" class="preview-img" />
      <view class="auto-badge" v-if="autoSnapped">
        <text class="auto-badge-text">智能抓拍</text>
      </view>
      <!-- AI 检测中遮罩 -->
      <view class="ai-checking-overlay" v-if="aiChecking">
        <text class="ai-checking-text">AI 检测中...</text>
      </view>
      <view class="preview-bar">
        <view class="pbtn pbtn-retake" @click="retake">
          <text class="pbtn-text">重新拍照</text>
        </view>
        <view class="pbtn pbtn-ok" @click="confirmPhoto" :class="{ 'pbtn-disabled': aiChecking }">
          <text class="pbtn-text">{{ aiChecking ? '检测中...' : '使用此照片' }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<!-- ===================== 逻辑层 ===================== -->
<script>
import dogDetector from '@nativeplugins/dog-detector/js/dog-detector.js'

export default {
  data() {
    return {
      mode: 'front',
      capturedImage: '',
      cameraReady: false,
      facing: 'environment',
      cameraCmd: null,
      failTimer: null,
      releasingSystemCam: false,
      detectState: 'init',
      stableProgress: 0,
      autoSnapped: false,
      // 端侧 AI 检测
      aiDetectorReady: false,
      aiChecking: false,
      aiResult: null
    }
  },
  computed: {
    modeLabel() {
      return { front: '正面照', side: '侧面照', nose: '鼻纹照' }[this.mode] || '拍照'
    },
    hintText() {
      if (this.mode === 'front') return '请让狗狗正面对准轮廓，确保五官清晰'
      if (this.mode === 'side') return '请拍摄狗狗完整侧面，包含头部、身体和四肢'
      return '请将鼻子对准中心圆圈，保持 10-15cm 距离'
    },
    detectStatusText() {
      var m = {
        init: '正在启动智能抓拍...',
        empty: '请将宠物对准画面中央',
        blurry: '画面模糊，请保持稳定',
        moving: '检测到移动，请保持不动',
        locking: '锁定中，保持不动...',
        captured: '抓拍成功！'
      }
      return m[this.detectState] || ''
    },
    detectStatusClass() {
      return 'detect-' + this.detectState
    }
  },
  onLoad(options) {
    if (options && options.mode) this.mode = options.mode
  },
  onReady() {
    this.initCamera()
    this.initAiDetector()
  },
  onUnload() {
    clearTimeout(this.failTimer)
    this.cameraCmd = { action: 'stop', ts: Date.now() }
    this.releaseAiDetector()
  },
  methods: {
    initCamera() {
      this.cameraCmd = {
        action: 'init',
        mode: this.mode,
        facingMode: this.facing,
        ts: Date.now()
      }
      this.failTimer = setTimeout(() => {
        if (!this.cameraReady) this.onCameraFail()
      }, 5000)
    },
    onCameraReady() {
      this.cameraReady = true
      clearTimeout(this.failTimer)
    },
    onCameraFail() {
      this.cameraReady = false
      this.openSystemCamera()
    },
    onSnapshotReady(filePath) {
      if (filePath) this.capturedImage = filePath
    },
    onAutoSnapshot(filePath) {
      if (filePath && !this.capturedImage) {
        this.autoSnapped = true
        this.capturedImage = filePath
        this.detectState = 'captured'
      }
    },
    onDetectStateChange(state) {
      this.detectState = state
    },
    onStableProgressChange(val) {
      this.stableProgress = val
    },
    doCapture() {
      if (this.cameraReady) {
        this.autoSnapped = false
        this.cameraCmd = { action: 'snapshot', ts: Date.now() }
      } else {
        this.openSystemCamera()
      }
    },
    doSwitch() {
      this.facing = this.facing === 'environment' ? 'user' : 'environment'
      this.cameraCmd = { action: 'switch', ts: Date.now() }
    },
    openSystemCamera() {
      if (this.releasingSystemCam) return
      this.releasingSystemCam = true
      clearTimeout(this.failTimer)
      this.cameraCmd = { action: 'stop', ts: Date.now() }
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['camera'],
        success: (res) => {
          this.autoSnapped = false
          this.capturedImage = res.tempFilePaths[0]
          this.releasingSystemCam = false
        },
        fail: (err) => {
          this.releasingSystemCam = false
          if (err && err.errMsg && !err.errMsg.includes('cancel')) {
            uni.showToast({ title: '无法打开相机', icon: 'none' })
          }
        },
        complete: () => { this.releasingSystemCam = false }
      })
    },
    chooseFromAlbum() {
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album'],
        success: (res) => {
          this.autoSnapped = false
          this.capturedImage = res.tempFilePaths[0]
        }
      })
    },
    retake() {
      this.capturedImage = ''
      this.autoSnapped = false
      this.cameraReady = false
      this.detectState = 'init'
      this.stableProgress = 0
      this.$nextTick(() => this.initCamera())
    },
    async confirmPhoto() {
      if (this.aiDetectorReady && this.capturedImage) {
        this.aiChecking = true
        try {
          const opts = this.capturedImage.startsWith('data:')
            ? { base64: this.capturedImage }
            : { filePath: this.capturedImage }
          const result = await dogDetector.detect(opts)
          this.aiResult = result
          if (!result.hasPet) {
            this.aiChecking = false
            uni.showModal({
              title: '未检测到宠物',
              content: '照片中未识别到狗狗或猫咪，确定要使用此照片吗？',
              confirmText: '仍然使用',
              cancelText: '重新拍照',
              success: (res) => {
                if (res.confirm) {
                  uni.$emit('cameraCapture', { mode: this.mode, imagePath: this.capturedImage, aiResult: this.aiResult })
                  setTimeout(() => uni.navigateBack(), 100)
                } else {
                  this.retake()
                }
              }
            })
            return
          }
        } catch (e) {
          console.warn('端侧检测跳过:', e.message)
        }
        this.aiChecking = false
      }
      uni.$emit('cameraCapture', { mode: this.mode, imagePath: this.capturedImage, aiResult: this.aiResult })
      setTimeout(() => uni.navigateBack(), 100)
    },
    // ==================== 端侧 AI 检测 ====================
    async initAiDetector() {
      if (!dogDetector.isAvailable()) return
      try {
        await dogDetector.init()
        this.aiDetectorReady = true
      } catch (e) {
        console.warn('端侧检测器初始化跳过:', e.message)
      }
    },
    releaseAiDetector() {
      if (this.aiDetectorReady) {
        dogDetector.release().catch(() => {})
        this.aiDetectorReady = false
      }
    },
    goBack() {
      uni.navigateBack()
    }
  }
}
</script>

<!-- ===================== 渲染层 (renderjs) ===================== -->
<script module="cam" lang="renderjs">
export default {
  data() {
    return {
      videoEl: null,
      stream: null,
      facing: 'environment',
      detectTimer: null,
      captured: false,
      currentMode: 'front',
      // 分析用 canvas（复用避免 GC）
      analysisCanvas: null,
      analysisCtx: null,
      // 帧间对比：存上一帧灰度数据
      prevGray: null,
      // 稳定计数器
      stableCount: 0,
      // 连续"有内容"帧计数
      contentCount: 0
    }
  },
  methods: {
    /* ========== 命令分发 ========== */
    async onCmd(cmd, _old, ownerVm) {
      if (!cmd) return
      try {
        if (cmd.action === 'init') {
          this.captured = false
          this.stableCount = 0
          this.contentCount = 0
          this.prevGray = null
          this.currentMode = cmd.mode
          await this.initCamera(cmd.mode, cmd.facingMode, ownerVm)
          this.startDetectLoop(ownerVm)
        }
        if (cmd.action === 'snapshot') this.takeSnapshot(ownerVm)
        if (cmd.action === 'switch')   await this.switchCamera(ownerVm)
        if (cmd.action === 'stop')     this.stopAll()
      } catch (e) {
        console.error('[cam renderjs]', e)
      }
    },

    /* ========== 分析循环（每 500ms） ========== */
    startDetectLoop(ownerVm) {
      this.stopDetectLoop()
      // 创建复用的分析 canvas（缩小到 80x60 降低计算量）
      if (!this.analysisCanvas) {
        this.analysisCanvas = document.createElement('canvas')
        this.analysisCanvas.width = 80
        this.analysisCanvas.height = 60
        this.analysisCtx = this.analysisCanvas.getContext('2d', { willReadFrequently: true })
      }
      var self = this
      // 先等 600ms 让相机稳定
      setTimeout(function() {
        ownerVm.callMethod('onDetectStateChange', 'empty')
        self.detectTimer = setInterval(function() {
          if (!self.captured) self.analyzeFrame(ownerVm)
        }, 500)
      }, 600)
    },

    stopDetectLoop() {
      if (this.detectTimer) {
        clearInterval(this.detectTimer)
        this.detectTimer = null
      }
    },

    /* ========== 核心：纯 Canvas 帧分析 ========== */
    analyzeFrame(ownerVm) {
      var video = this.videoEl
      if (!video || !video.videoWidth || video.readyState < 2) return

      var W = 80, H = 60
      var ctx = this.analysisCtx

      // 把当前视频帧画到 80x60 小 canvas
      ctx.drawImage(video, 0, 0, W, H)
      var imgData = ctx.getImageData(0, 0, W, H)
      var px = imgData.data // RGBA

      // --- 1. 提取灰度 ---
      var gray = new Uint8Array(W * H)
      for (var i = 0; i < W * H; i++) {
        var r = px[i * 4], g = px[i * 4 + 1], b = px[i * 4 + 2]
        gray[i] = (r * 77 + g * 150 + b * 29) >> 8
      }

      // --- 2. 画面中心区域的边缘密度（判断"有东西"） ---
      // 取中间 60% 区域
      var cx0 = Math.floor(W * 0.2), cx1 = Math.floor(W * 0.8)
      var cy0 = Math.floor(H * 0.2), cy1 = Math.floor(H * 0.8)
      var edgeSum = 0, edgeCount = 0
      for (var y = cy0 + 1; y < cy1 - 1; y++) {
        for (var x = cx0 + 1; x < cx1 - 1; x++) {
          var idx = y * W + x
          // Sobel-like gradient magnitude
          var gx = gray[idx + 1] - gray[idx - 1]
          var gy = gray[idx + W] - gray[idx - W]
          edgeSum += Math.abs(gx) + Math.abs(gy)
          edgeCount++
        }
      }
      var edgeDensity = edgeSum / edgeCount

      // --- 3. 清晰度（全局 Laplacian 方差） ---
      var lapSum = 0, lapCount = 0
      for (var y = 1; y < H - 1; y++) {
        // 每隔一行算（减少计算）
        if (y % 2 !== 0) continue
        for (var x = 1; x < W - 1; x++) {
          var idx = y * W + x
          var lap = 4 * gray[idx] - gray[idx - 1] - gray[idx + 1] - gray[idx - W] - gray[idx + W]
          lapSum += lap * lap
          lapCount++
        }
      }
      var sharpness = lapSum / lapCount

      // --- 4. 帧间差异（运动检测） ---
      var motionScore = 0
      if (this.prevGray) {
        var diffSum = 0
        for (var i = 0; i < W * H; i++) {
          var d = Math.abs(gray[i] - this.prevGray[i])
          if (d > 15) diffSum += d
        }
        motionScore = diffSum / (W * H)
      }
      this.prevGray = gray

      // --- 5. 状态判定 ---
      //  阈值（经验值，可微调）
      var EDGE_THRESHOLD = 12      // 中心有足够纹理/边缘 → 有内容
      var SHARP_THRESHOLD = 40     // Laplacian 方差 > 40 → 清晰
      var MOTION_THRESHOLD = 3.5   // 帧差 < 3.5 → 静止
      var STABLE_NEEDED = 2        // 连续 2 次满足 → 触发（2 * 500ms = 1 秒）

      var hasContent = edgeDensity > EDGE_THRESHOLD
      var isSharp = sharpness > SHARP_THRESHOLD
      var isStill = motionScore < MOTION_THRESHOLD

      if (!hasContent) {
        this.stableCount = 0
        this.contentCount = 0
        ownerVm.callMethod('onDetectStateChange', 'empty')
        ownerVm.callMethod('onStableProgressChange', 0)
        return
      }

      this.contentCount++
      // 刚进入画面的前 2 帧不算（避免刚移入就拍）
      if (this.contentCount < 2) {
        ownerVm.callMethod('onDetectStateChange', 'empty')
        ownerVm.callMethod('onStableProgressChange', 0)
        return
      }

      if (!isSharp) {
        this.stableCount = Math.max(0, this.stableCount - 1)
        ownerVm.callMethod('onDetectStateChange', 'blurry')
        var pct = Math.min(100, Math.round((this.stableCount / STABLE_NEEDED) * 100))
        ownerVm.callMethod('onStableProgressChange', pct)
        return
      }

      if (!isStill) {
        this.stableCount = Math.max(0, Math.floor(this.stableCount * 0.5))
        ownerVm.callMethod('onDetectStateChange', 'moving')
        var pct = Math.min(100, Math.round((this.stableCount / STABLE_NEEDED) * 100))
        ownerVm.callMethod('onStableProgressChange', pct)
        return
      }

      // 全部通过 → 累加稳定计数
      this.stableCount++
      var pct = Math.min(100, Math.round((this.stableCount / STABLE_NEEDED) * 100))
      ownerVm.callMethod('onStableProgressChange', pct)
      ownerVm.callMethod('onDetectStateChange', 'locking')

      if (this.stableCount >= STABLE_NEEDED) {
        this.captured = true
        this.stopDetectLoop()
        var self = this
        setTimeout(function() {
          self.takeAutoSnapshot(ownerVm)
        }, 150)
      }
    },

    /* ========== 自动抓拍 ========== */
    takeAutoSnapshot(ownerVm) {
      var video = this.videoEl
      if (!video || !video.videoWidth) return

      var canvas = document.createElement('canvas')
      canvas.width = video.videoWidth
      canvas.height = video.videoHeight
      canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height)
      var dataUrl = canvas.toDataURL('image/jpeg', 0.95)

      if (typeof plus !== 'undefined' && plus.nativeObj && plus.nativeObj.Bitmap) {
        var bmpId = 'autosnap_' + Date.now()
        var bmp = new plus.nativeObj.Bitmap(bmpId)
        bmp.loadBase64Data(dataUrl, function() {
          var fn = '_doc/camera_auto_' + Date.now() + '.jpg'
          bmp.save(fn, { overwrite: true, quality: 95 }, function(e) {
            bmp.clear()
            ownerVm.callMethod('onAutoSnapshot', e.target)
          }, function() {
            bmp.clear()
            ownerVm.callMethod('onAutoSnapshot', dataUrl)
          })
        }, function() {
          bmp.clear()
          ownerVm.callMethod('onAutoSnapshot', dataUrl)
        })
      } else {
        ownerVm.callMethod('onAutoSnapshot', dataUrl)
      }
    },

    /* ========== 初始化相机 ========== */
    async initCamera(mode, facingMode, ownerVm) {
      var box = document.getElementById('cameraBox')
      if (!box) return

      while (box.firstChild) box.removeChild(box.firstChild)

      var wrap = document.createElement('div')
      wrap.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;overflow:hidden;background:#000;'

      var video = document.createElement('video')
      video.autoplay = true
      video.setAttribute('playsinline', '')
      video.setAttribute('webkit-playsinline', '')
      video.muted = true
      video.style.cssText = 'width:100%;height:100%;object-fit:cover;'
      wrap.appendChild(video)
      this.videoEl = video

      var overlay = document.createElement('div')
      overlay.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;display:flex;align-items:center;justify-content:center;pointer-events:none;z-index:3;'
      overlay.innerHTML = this.buildSvg(mode)
      wrap.appendChild(overlay)

      box.appendChild(wrap)

      this.facing = facingMode || 'environment'
      try {
        await this.startStream()
        ownerVm.callMethod('onCameraReady')
      } catch (e) {
        console.error('getUserMedia fail:', e)
        ownerVm.callMethod('onCameraFail')
      }
    },

    /* ========== 视频流 ========== */
    async startStream() {
      this.stopStream()
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('getUserMedia not supported')
      }
      this.stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: this.facing, width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: false
      })
      if (this.videoEl) this.videoEl.srcObject = this.stream
    },

    stopStream() {
      if (this.stream) {
        this.stream.getTracks().forEach(function(t) { t.stop() })
        this.stream = null
      }
    },

    async switchCamera(ownerVm) {
      this.facing = this.facing === 'environment' ? 'user' : 'environment'
      try { await this.startStream() } catch (e) { console.error('switch fail', e) }
    },

    /* ========== 手动快照 ========== */
    takeSnapshot(ownerVm) {
      this.captured = true
      this.stopDetectLoop()

      var video = this.videoEl
      if (!video || !video.videoWidth) {
        ownerVm.callMethod('onCameraFail')
        return
      }
      var canvas = document.createElement('canvas')
      canvas.width = video.videoWidth
      canvas.height = video.videoHeight
      canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height)
      var dataUrl = canvas.toDataURL('image/jpeg', 0.92)

      if (typeof plus !== 'undefined' && plus.nativeObj && plus.nativeObj.Bitmap) {
        var bmpId = 'snap_' + Date.now()
        var bmp = new plus.nativeObj.Bitmap(bmpId)
        bmp.loadBase64Data(dataUrl, function() {
          var fn = '_doc/camera_' + Date.now() + '.jpg'
          bmp.save(fn, { overwrite: true, quality: 92 }, function(e) {
            bmp.clear()
            ownerVm.callMethod('onSnapshotReady', e.target)
          }, function() {
            bmp.clear()
            ownerVm.callMethod('onSnapshotReady', dataUrl)
          })
        }, function() {
          bmp.clear()
          ownerVm.callMethod('onSnapshotReady', dataUrl)
        })
      } else {
        ownerVm.callMethod('onSnapshotReady', dataUrl)
      }
    },

    stopAll() {
      this.stopDetectLoop()
      this.stopStream()
      if (this.videoEl) { this.videoEl.srcObject = null; this.videoEl = null }
    },

    /* ========== SVG 虚线轮廓 ========== */
    buildSvg(mode) {
      if (mode === 'front') return this.svgFront()
      if (mode === 'side')  return this.svgSide()
      return this.svgNose()
    },

    svgFront() {
      return '<svg viewBox="0 0 500 440" style="width:88vw;max-width:600px;height:auto;">'
        + '<ellipse cx="250" cy="230" rx="150" ry="170" fill="none" stroke="rgba(255,255,255,0.78)" stroke-width="2.5" stroke-dasharray="14 8"/>'
        + '<ellipse cx="115" cy="60" rx="45" ry="60" fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="2" stroke-dasharray="12 7"/>'
        + '<ellipse cx="385" cy="60" rx="45" ry="60" fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="2" stroke-dasharray="12 7"/>'
        + '<ellipse cx="195" cy="220" rx="22" ry="18" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="2" stroke-dasharray="8 6"/>'
        + '<ellipse cx="305" cy="220" rx="22" ry="18" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="2" stroke-dasharray="8 6"/>'
        + '<ellipse cx="250" cy="310" rx="28" ry="23" fill="none" stroke="rgba(16,185,129,0.95)" stroke-width="2.5" stroke-dasharray="10 6"/>'
        + '</svg>'
    },

    svgSide() {
      return '<svg viewBox="60 0 460 400" style="width:125vw;max-width:950px;height:auto;">'
        + '<path d="'
        + 'M 75,185'
        + ' C 70,155 92,118 125,102'
        + ' C 142,94 148,62 160,44'
        + ' C 174,28 180,74 183,98'
        + ' L 200,96'
        + ' Q 320,78 440,96'
        + ' C 468,102 495,52 515,32'
        + ' C 520,27 518,65 504,100'
        + ' C 492,128 486,152 484,172'
        + ' L 478,305'
        + ' Q 476,338 468,355'
        + ' L 452,355'
        + ' Q 444,338 442,305'
        + ' L 432,248'
        + ' Q 365,275 295,275'
        + ' L 238,305'
        + ' Q 236,338 228,355'
        + ' L 212,355'
        + ' Q 204,338 202,305'
        + ' L 192,248'
        + ' C 158,232 122,214 100,200'
        + ' C 80,190 75,185 75,185 Z'
        + '" fill="none" stroke="rgba(255,255,255,0.72)" stroke-width="2.5" stroke-dasharray="14 8" stroke-linejoin="round"/>'
        + '</svg>'
    },

    svgNose() {
      return '<svg viewBox="0 0 340 340" style="width:55vw;max-width:340px;height:auto;">'
        + '<circle cx="170" cy="170" r="165" fill="none" stroke="rgba(255,255,255,0.62)" stroke-width="3" stroke-dasharray="16 8"/>'
        + '<circle cx="170" cy="170" r="93" fill="none" stroke="rgba(16,185,129,0.9)" stroke-width="3"/>'
        + '<line x1="77" y1="170" x2="263" y2="170" stroke="rgba(16,185,129,0.5)" stroke-width="1.5"/>'
        + '<line x1="170" y1="77" x2="170" y2="263" stroke="rgba(16,185,129,0.5)" stroke-width="1.5"/>'
        + '</svg>'
    }
  }
}
</script>

<style scoped>
.camera-page {
  position: relative;
  width: 100%;
  height: 100vh;
  background: #000;
  overflow: hidden;
}
.camera-stage {
  position: relative;
  width: 100%;
  height: 100vh;
}
.camera-box {
  position: absolute;
  left: 0; top: 0; right: 0; bottom: 0;
  z-index: 1;
}

/* ---- 顶部栏 ---- */
.top-bar {
  position: fixed;
  left: 0; top: 0; right: 0;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 55rpx 30rpx 18rpx;
  background: linear-gradient(180deg, rgba(0,0,0,0.55) 0%, transparent 100%);
}
.tb-back {
  width: 72rpx; height: 72rpx;
  background: rgba(0,0,0,0.4);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
}
.tb-x { font-size: 34rpx; color: #fff; }
.tb-title { font-size: 32rpx; font-weight: 600; color: #fff; }
.tb-spacer { width: 72rpx; }

/* ---- 模式胶囊 ---- */
.mode-pill {
  position: fixed;
  top: 150rpx;
  left: 0; right: 0;
  z-index: 20;
  display: flex;
  justify-content: center;
}
.pill-text {
  background: rgba(0,0,0,0.5);
  color: #fff;
  font-size: 26rpx;
  padding: 8rpx 32rpx;
  border-radius: 28rpx;
}

/* ---- 检测状态提示 ---- */
.detect-status {
  position: fixed;
  top: 210rpx;
  left: 0; right: 0;
  z-index: 20;
  display: flex;
  justify-content: center;
}
.detect-text {
  font-size: 24rpx;
  padding: 8rpx 28rpx;
  border-radius: 24rpx;
  font-weight: 500;
}
.detect-init .detect-text {
  background: rgba(100,100,100,0.7);
  color: #ccc;
}
.detect-empty .detect-text {
  background: rgba(59,130,246,0.6);
  color: #fff;
}
.detect-blurry .detect-text,
.detect-moving .detect-text {
  background: rgba(245,158,11,0.7);
  color: #fff;
}
.detect-locking .detect-text {
  background: rgba(16,185,129,0.8);
  color: #fff;
}
.detect-captured .detect-text {
  background: rgba(16,185,129,0.95);
  color: #fff;
}

/* ---- 抓拍进度条 ---- */
.capture-progress-wrap {
  position: fixed;
  top: 268rpx;
  left: 80rpx;
  right: 80rpx;
  z-index: 20;
  height: 8rpx;
  background: rgba(255,255,255,0.2);
  border-radius: 4rpx;
  overflow: hidden;
}
.capture-progress-bar {
  height: 100%;
  background: linear-gradient(90deg, #10b981, #34d399);
  border-radius: 4rpx;
  transition: width 0.3s ease;
}

/* ---- 提示 ---- */
.hint-bar {
  position: fixed;
  left: 40rpx; right: 40rpx;
  bottom: 290rpx;
  z-index: 20;
  display: flex;
  justify-content: center;
}
.hint-text {
  color: #fff;
  font-size: 25rpx;
  background: rgba(0,0,0,0.5);
  padding: 12rpx 22rpx;
  border-radius: 10rpx;
  text-align: center;
}

/* ---- 底部控制栏 ---- */
.ctrl-bar {
  position: fixed;
  left: 0; right: 0; bottom: 0;
  z-index: 20;
  height: 230rpx;
  background: linear-gradient(0deg, rgba(0,0,0,0.8) 60%, transparent 100%);
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 0 50rpx 45rpx;
}
.ctrl-side {
  width: 100rpx; height: 100rpx;
  border-radius: 50rpx;
  background: rgba(255,255,255,0.18);
  display: flex; align-items: center; justify-content: center;
}
.ctrl-label { color: #fff; font-size: 24rpx; }
.shutter {
  width: 150rpx; height: 150rpx;
  border-radius: 75rpx;
  background: rgba(255,255,255,0.3);
  display: flex; align-items: center; justify-content: center;
}
.shutter-inner {
  width: 118rpx; height: 118rpx;
  border-radius: 59rpx;
  background: #fff;
}

/* ---- 预览 ---- */
.preview-stage {
  position: fixed;
  left: 0; top: 0; right: 0; bottom: 0;
  z-index: 100;
  background: #000;
  display: flex;
  flex-direction: column;
}
.preview-img { flex: 1; width: 100%; }
.auto-badge {
  position: absolute;
  top: 100rpx;
  left: 0; right: 0;
  display: flex;
  justify-content: center;
  z-index: 101;
}
.auto-badge-text {
  background: linear-gradient(135deg, #10b981, #059669);
  color: #fff;
  font-size: 26rpx;
  font-weight: 600;
  padding: 10rpx 36rpx;
  border-radius: 28rpx;
  box-shadow: 0 4rpx 16rpx rgba(16,185,129,0.4);
}
.preview-bar {
  display: flex;
  gap: 24rpx;
  padding: 30rpx 40rpx 80rpx;
  background: rgba(0,0,0,0.85);
}
.pbtn {
  flex: 1;
  height: 96rpx;
  display: flex; align-items: center; justify-content: center;
  border-radius: 48rpx;
}
.pbtn-retake {
  background: rgba(255,255,255,0.15);
  border: 2rpx solid rgba(255,255,255,0.3);
}
.pbtn-ok {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
}
.pbtn-text { font-size: 30rpx; font-weight: 600; color: #fff; }
.pbtn-disabled { opacity: 0.5; pointer-events: none; }

/* ---- AI 检测中遮罩 ---- */
.ai-checking-overlay {
  position: absolute;
  left: 0; top: 0; right: 0; bottom: 0;
  z-index: 102;
  background: rgba(0,0,0,0.45);
  display: flex;
  align-items: center;
  justify-content: center;
}
.ai-checking-text {
  color: #fff;
  font-size: 32rpx;
  font-weight: 600;
  padding: 20rpx 40rpx;
  background: rgba(16,185,129,0.85);
  border-radius: 16rpx;
}
</style>
