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

      <!-- 基础检测状态（不依赖 AI） -->
      <view class="detect-status" :class="detectStatusClass">
        <text class="detect-text">{{ detectStatusText }}</text>
      </view>

      <!-- AI 常驻徽章（独立于基础稳定抓拍） -->
      <view class="ai-badge-wrap" @click="onAiBadgeTap">
        <view class="ai-badge" :class="aiBadgeClass">
          <text class="ai-dot" :class="aiDotClass"></text>
          <text class="ai-badge-text">{{ aiBadgeText }}</text>
        </view>
      </view>

      <!-- 抓拍进度条 -->
      <view class="capture-progress-wrap" v-if="stableProgress > 0">
        <view class="capture-progress-bar" :style="{ width: stableProgress + '%' }" />
      </view>

      <!-- 相机启动失败提示 -->
      <view class="cam-err-wrap" v-if="cameraErrorHint" @click="showCameraErrorDetail">
        <text class="cam-err-text">{{ cameraErrorHint }}</text>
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

<!-- ===================== 逻辑层（service） ===================== -->
<script>
import catDetector from '@nativeplugins/cat-detector/js/cat-detector.js'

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

      cameraErrorHint: '',
      cameraErrorDetail: '',

      aiDetectorReady: false,
      aiChecking: false,
      aiResult: null,

      aiStatus: 'init',
      aiLiveTimer: null,
      aiLiveBusy: false,
      aiLiveFails: 0,
      AI_LIVE_INTERVAL: 1500,
      AI_LIVE_MAX_FAILS: 3,
      aiLiveState: 'idle',
      aiFailHint: '',
      aiFailDetail: '',

      /** AI init 完成后用于门控：仅当 AI 可用且上一帧未检出宠时禁止自动稳定/自动抓拍（手动快门仍可用） */
      aiInitDone: false,
      lastLiveHasPet: false
    }
  },
  computed: {
    modeLabel() {
      return { front: '正面照', side: '侧面照', nose: '面部特写' }[this.mode] || '拍照'
    },
    hintText() {
      if (this.mode === 'front') return '请让猫咪正面对准轮廓，确保五官清晰'
      if (this.mode === 'side') return '请拍摄猫咪完整侧面，包含头部、身体和四肢'
      return '请将面部或鼻周对准中心区域，保持 10-15cm 距离'
    },
    detectStatusText() {
      const m = {
        init: '正在启动取景...',
        empty: '请将猫咪对准画面中央',
        blurry: '画面模糊，请保持稳定',
        moving: '检测到移动，请保持不动',
        locking: '锁定中，保持不动...',
        captured: '抓拍成功！'
      }
      return m[this.detectState] || ''
    },
    detectStatusClass() {
      return 'detect-' + this.detectState
    },
    aiBadgeText() {
      if (this.aiStatus === 'init') return 'AI 智能检测初始化中…'
      if (this.aiStatus === 'failed') {
        return this.aiFailHint || 'AI 未生效（使用基础抓拍），点击查看原因'
      }
      const m = {
        idle: 'AI 已就绪，等待画面…',
        checking: 'AI 实时检测中…',
        pet: 'AI 已识别到猫咪（活体辅助）',
        empty: 'AI 未在画面中识别到猫咪'
      }
      return m[this.aiLiveState] || 'AI 已就绪'
    },
    aiBadgeClass() {
      if (this.aiStatus === 'init') return 'ai-badge-init'
      if (this.aiStatus === 'failed') return 'ai-badge-failed'
      return 'ai-badge-' + (this.aiLiveState || 'idle')
    },
    aiDotClass() {
      if (this.aiStatus === 'init') return 'ai-dot-init'
      if (this.aiStatus === 'failed') return 'ai-dot-failed'
      return 'ai-dot-ready'
    }
  },
  onLoad(options) {
    if (options && options.mode) this.mode = options.mode
  },
  onReady() {
    this.ensureAppPermissions(() => {
      this.initCamera()
      /* 必须先让 cameraCmd(init) 进入视图层；若紧接着同步执行 initAiDetector，
         插件不可用时会立刻 pushAutoGate(updateGate)，在同一时刻覆盖掉 init，
         renderjs 收不到拉流指令 → 黑屏超时。延后到下一帧再跑 AI。 */
      this.$nextTick(() => {
        this.initAiDetector()
      })
    })
  },
  onUnload() {
    clearTimeout(this.failTimer)
    this.stopAiLiveLoop()
    this.cameraCmd = { action: 'stop', ts: Date.now() }
    this.releaseAiDetector()
  },
  methods: {
    ensureAppPermissions(done) {
      try {
        if (typeof plus !== 'undefined' && plus.android && typeof plus.android.requestPermissions === 'function') {
          plus.android.requestPermissions(
            ['android.permission.CAMERA'],
            () => { done && done() },
            () => { done && done() }
          )
          return
        }
      } catch (e) {}
      done && done()
    },
    /** AI 不可用 → 允许自动稳定；AI 可用 → 仅检出宠物后允许自动稳定（与流程图一致） */
    computeAllowAutoStable() {
      if (!this.aiInitDone) return true
      if (!this.aiDetectorReady) return true
      return !!this.lastLiveHasPet
    },
    pushAutoGate() {
      const allowAutoStable = this.computeAllowAutoStable()
      this.cameraCmd = { action: 'updateGate', allowAutoStable, ts: Date.now() }
    },
    initCamera() {
      clearTimeout(this.failTimer)
      this.cameraErrorHint = ''
      this.cameraErrorDetail = ''
      this.cameraReady = false
      this.cameraCmd = {
        action: 'init',
        mode: this.mode,
        facingMode: this.facing,
        ts: Date.now()
      }
      this.failTimer = setTimeout(() => {
        if (!this.cameraReady) {
          this.cameraErrorHint = this.cameraErrorHint || '相机启动超时（点击查看原因 / 改用系统相机）'
          this.cameraErrorDetail = this.cameraErrorDetail
            || '超时未收到 loadedmetadata/playing 事件。\n\n可能原因：\n1) WebView 未授予摄像头权限\n2) 当前 WebView 不支持 getUserMedia / WebRTC\n3) 摄像头被其它 App 占用\n\n点击下方快门或相册继续：快门会自动调用系统相机拍照。'
          uni.showToast({ title: '相机启动超时，可点快门调系统相机', icon: 'none', duration: 2200 })
        }
      }, 6000)
    },

    /* ===== renderjs 回调 ===== */
    onCameraReady() {
      this.cameraReady = true
      this.cameraErrorHint = ''
      this.cameraErrorDetail = ''
      clearTimeout(this.failTimer)
      this.pushAutoGate()
    },
    onCameraFail(msg) {
      this.cameraReady = false
      clearTimeout(this.failTimer)
      const reason = msg || 'unknown'
      this.cameraErrorHint = '实时取景启动失败（点击查看原因 / 改用系统相机）'
      this.cameraErrorDetail = '原因：' + reason + '\n\n可能情况：\n1) 未授予摄像头权限\n2) 当前 WebView 不支持 getUserMedia\n3) 打包未勾选 Camera 模块\n\n此时：点击快门会自动调用系统相机；相册、轮廓、基础功能仍可用。'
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
    onDetectStateChange(state) { this.detectState = state },
    onStableProgressChange(val) { this.stableProgress = val },
    onAiFrame(dataUrl) {
      if (!dataUrl || !this.aiDetectorReady) { this.aiLiveBusy = false; return }
      this._runAiDetect(dataUrl)
    },

    /* ===== 操作 ===== */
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
        },
        fail: (err) => {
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
      this.aiResult = null
      this.lastLiveHasPet = false
      this.stopAiLiveLoop()
      this.$nextTick(() => {
        this.initCamera()
        if (this.aiDetectorReady) this.startAiLiveLoop()
        this.pushAutoGate()
      })
    },
    async confirmPhoto() {
      if (this.aiDetectorReady && this.capturedImage) {
        this.aiChecking = true
        try {
          const opts = this.capturedImage.startsWith('data:')
            ? { base64: this.capturedImage }
            : { filePath: this.capturedImage }
          const result = await catDetector.detect(opts)
          this.aiResult = result
          if (!result.hasPet) {
            this.aiChecking = false
            uni.showModal({
              title: '未检测到猫咪',
              content: '照片中未识别到猫咪，确定要使用此照片吗？',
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
          console.warn('端侧检测跳过:', e && e.message)
        }
        this.aiChecking = false
      }
      uni.$emit('cameraCapture', { mode: this.mode, imagePath: this.capturedImage, aiResult: this.aiResult })
      setTimeout(() => uni.navigateBack(), 100)
    },

    /* ===== AI（独立，失败只改徽章） ===== */
    markAiFailed(hint, detail) {
      this.aiDetectorReady = false
      this.aiStatus = 'failed'
      this.aiLiveState = 'idle'
      this.aiFailHint = hint
      this.aiFailDetail = detail
      this.stopAiLiveLoop()
      this.pushAutoGate()
    },
    async initAiDetector() {
      this.aiStatus = 'init'
      this.aiDetectorReady = false
      try {
        try {
          if (!catDetector.isAvailable()) {
            this.markAiFailed(
              'AI 未生效：未检测到原生插件（使用基础抓拍，点击查看原因）',
              'cat-detector 原生插件不可用。\n\n可能原因：\n1) 打包时未勾选 cat-detector\n2) 基座/正式包未同步 manifest\n3) aar 版本与 js 桥接不一致\n\n已自动使用「基础稳定抓拍」。'
            )
            return
          }
        } catch (e) {
          this.markAiFailed(
            'AI 未生效：插件加载异常（使用基础抓拍，点击查看原因）',
              'requireNativePlugin(cat-detector) 抛出异常：' + ((e && e.message) ? e.message : String(e))
          )
          return
        }
        try {
          await catDetector.init()
          this.aiDetectorReady = true
          this.aiStatus = 'ready'
          this.aiFailHint = ''
          this.aiFailDetail = ''
          this.startAiLiveLoop()
        } catch (e) {
          this.markAiFailed(
            'AI 未生效：模型初始化失败（使用基础抓拍，点击查看原因）',
            'cat-detector.init 失败：' + ((e && e.message) ? e.message : String(e))
          )
        }
      } finally {
        this.aiInitDone = true
        this.pushAutoGate()
      }
    },
    releaseAiDetector() {
      if (this.aiDetectorReady) {
        catDetector.release().catch(() => {})
        this.aiDetectorReady = false
      }
    },
    startAiLiveLoop() {
      if (this.aiLiveTimer) return
      if (!this.aiDetectorReady) return
      this.aiLiveState = 'checking'
      this.aiLiveFails = 0
      const self = this
      this.aiLiveTimer = setInterval(function () {
        if (self.capturedImage) return
        if (!self.aiDetectorReady) return
        if (self.aiLiveBusy) return
        if (!self.cameraReady) return
        self.aiLiveBusy = true
        self.cameraCmd = { action: 'aiFrame', ts: Date.now() }
      }, this.AI_LIVE_INTERVAL)
    },
    stopAiLiveLoop() {
      if (this.aiLiveTimer) {
        clearInterval(this.aiLiveTimer)
        this.aiLiveTimer = null
      }
      this.aiLiveBusy = false
    },
    async _runAiDetect(dataUrl) {
      try {
        const result = await catDetector.detect({ base64: dataUrl })
        if (!this.aiDetectorReady) return
        if (result && result.hasPet) {
          this.aiLiveState = 'pet'
          this.lastLiveHasPet = true
        } else {
          this.aiLiveState = 'empty'
          this.lastLiveHasPet = false
        }
        this.pushAutoGate()
        this.aiLiveFails = 0
      } catch (e) {
        this.aiLiveFails += 1
        if (this.aiLiveFails >= this.AI_LIVE_MAX_FAILS) {
          this.markAiFailed(
            'AI 实时检测失败（使用基础抓拍，点击查看原因）',
            '实时 AI 检测连续失败：' + ((e && e.message) ? e.message : String(e)) + '\n\n已退回「基础稳定抓拍」。\n\n提示：若原生插件仅支持 filePath 输入而不支持 base64，将表现为实时检测一直失败。'
          )
        }
      } finally {
        this.aiLiveBusy = false
      }
    },
    onAiBadgeTap() {
      if (this.aiStatus === 'failed') {
        uni.showModal({
          title: 'AI 未生效',
          content: this.aiFailDetail || '未记录详细原因',
          showCancel: false,
          confirmText: '我知道了'
        })
      }
    },
    showCameraErrorDetail() {
      uni.showModal({
        title: '实时取景未启动',
        content: this.cameraErrorDetail || this.cameraErrorHint || '未记录详细原因',
        showCancel: false,
        confirmText: '我知道了'
      })
    },
    goBack() { uni.navigateBack() }
  }
}
</script>

<!-- ===================== 渲染层（renderjs） ===================== -->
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
      analysisCanvas: null,
      analysisCtx: null,
      prevGray: null,
      stableCount: 0,
      contentCount: 0,
      objectUrl: null,
      notifiedReady: false,
      /** 由逻辑层 updateGate 同步：false 时仅跳过自动稳定/自动抓拍，手动快门不变 */
      allowAutoStable: true
    }
  },
  methods: {
    async onCmd(cmd, _old, ownerVm) {
      if (!cmd) return
      try {
        if (cmd.action === 'init') {
          this.captured = false
          this.stableCount = 0
          this.contentCount = 0
          this.prevGray = null
          this.notifiedReady = false
          this.currentMode = cmd.mode
          await this.initCamera(cmd.mode, cmd.facingMode, ownerVm)
          this.startDetectLoop(ownerVm)
        }
        if (cmd.action === 'updateGate') {
          this.allowAutoStable = cmd.allowAutoStable !== false
          return
        }
        if (cmd.action === 'snapshot') this.takeSnapshot(ownerVm)
        if (cmd.action === 'switch')   await this.switchCamera(ownerVm)
        if (cmd.action === 'stop')     this.stopAll()
        if (cmd.action === 'aiFrame')  this.grabAiFrame(ownerVm)
      } catch (e) {
        console.error('[cam renderjs]', e)
        ownerVm.callMethod('onCameraFail', (e && e.message) ? e.message : String(e))
      }
    },

    startDetectLoop(ownerVm) {
      this.stopDetectLoop()
      if (!this.analysisCanvas) {
        this.analysisCanvas = document.createElement('canvas')
        this.analysisCanvas.width = 80
        this.analysisCanvas.height = 60
        this.analysisCtx = this.analysisCanvas.getContext('2d', { willReadFrequently: true })
      }
      const self = this
      setTimeout(function() {
        ownerVm.callMethod('onDetectStateChange', 'empty')
        self.detectTimer = setInterval(function() {
          if (!self.captured) self.analyzeFrame(ownerVm)
        }, 500)
      }, 600)
    },
    stopDetectLoop() {
      if (this.detectTimer) { clearInterval(this.detectTimer); this.detectTimer = null }
    },

    analyzeFrame(ownerVm) {
      const video = this.videoEl
      if (!video || !video.videoWidth || video.readyState < 2) return
      if (!this.allowAutoStable) {
        this.stableCount = 0
        this.contentCount = 0
        this.prevGray = null
        ownerVm.callMethod('onDetectStateChange', 'empty')
        ownerVm.callMethod('onStableProgressChange', 0)
        return
      }
      const W = 80, H = 60
      const ctx = this.analysisCtx
      ctx.drawImage(video, 0, 0, W, H)
      const imgData = ctx.getImageData(0, 0, W, H)
      const px = imgData.data

      const gray = new Uint8Array(W * H)
      for (let i = 0; i < W * H; i++) {
        const r = px[i * 4], g = px[i * 4 + 1], b = px[i * 4 + 2]
        gray[i] = (r * 77 + g * 150 + b * 29) >> 8
      }

      const cx0 = Math.floor(W * 0.2), cx1 = Math.floor(W * 0.8)
      const cy0 = Math.floor(H * 0.2), cy1 = Math.floor(H * 0.8)
      let edgeSum = 0, edgeCount = 0
      for (let y = cy0 + 1; y < cy1 - 1; y++) {
        for (let x = cx0 + 1; x < cx1 - 1; x++) {
          const idx = y * W + x
          const gx = gray[idx + 1] - gray[idx - 1]
          const gy = gray[idx + W] - gray[idx - W]
          edgeSum += Math.abs(gx) + Math.abs(gy)
          edgeCount++
        }
      }
      const edgeDensity = edgeSum / edgeCount

      let lapSum = 0, lapCount = 0
      for (let y = 1; y < H - 1; y++) {
        if (y % 2 !== 0) continue
        for (let x = 1; x < W - 1; x++) {
          const idx = y * W + x
          const lap = 4 * gray[idx] - gray[idx - 1] - gray[idx + 1] - gray[idx - W] - gray[idx + W]
          lapSum += lap * lap
          lapCount++
        }
      }
      const sharpness = lapSum / lapCount

      let motionScore = 0
      if (this.prevGray) {
        let diffSum = 0
        for (let i = 0; i < W * H; i++) {
          const d = Math.abs(gray[i] - this.prevGray[i])
          if (d > 15) diffSum += d
        }
        motionScore = diffSum / (W * H)
      }
      this.prevGray = gray

      const EDGE_THRESHOLD = 12
      const SHARP_THRESHOLD = 40
      const MOTION_THRESHOLD = 3.5
      const STABLE_NEEDED = 2

      const hasContent = edgeDensity > EDGE_THRESHOLD
      const isSharp = sharpness > SHARP_THRESHOLD
      const isStill = motionScore < MOTION_THRESHOLD

      if (!hasContent) {
        this.stableCount = 0
        this.contentCount = 0
        ownerVm.callMethod('onDetectStateChange', 'empty')
        ownerVm.callMethod('onStableProgressChange', 0)
        return
      }

      this.contentCount++
      if (this.contentCount < 2) {
        ownerVm.callMethod('onDetectStateChange', 'empty')
        ownerVm.callMethod('onStableProgressChange', 0)
        return
      }

      if (!isSharp) {
        this.stableCount = Math.max(0, this.stableCount - 1)
        ownerVm.callMethod('onDetectStateChange', 'blurry')
        ownerVm.callMethod('onStableProgressChange', Math.min(100, Math.round((this.stableCount / STABLE_NEEDED) * 100)))
        return
      }
      if (!isStill) {
        this.stableCount = Math.max(0, Math.floor(this.stableCount * 0.5))
        ownerVm.callMethod('onDetectStateChange', 'moving')
        ownerVm.callMethod('onStableProgressChange', Math.min(100, Math.round((this.stableCount / STABLE_NEEDED) * 100)))
        return
      }

      this.stableCount++
      ownerVm.callMethod('onStableProgressChange', Math.min(100, Math.round((this.stableCount / STABLE_NEEDED) * 100)))
      ownerVm.callMethod('onDetectStateChange', 'locking')

      if (this.stableCount >= STABLE_NEEDED) {
        this.captured = true
        this.stopDetectLoop()
        const self = this
        setTimeout(function() { self.takeAutoSnapshot(ownerVm) }, 150)
      }
    },

    takeAutoSnapshot(ownerVm) {
      const video = this.videoEl
      if (!video || !video.videoWidth) return
      const canvas = document.createElement('canvas')
      canvas.width = video.videoWidth
      canvas.height = video.videoHeight
      canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height)
      const dataUrl = canvas.toDataURL('image/jpeg', 0.95)
      if (typeof plus !== 'undefined' && plus.nativeObj && plus.nativeObj.Bitmap) {
        const bmpId = 'autosnap_' + Date.now()
        const bmp = new plus.nativeObj.Bitmap(bmpId)
        bmp.loadBase64Data(dataUrl, function() {
          const fn = '_doc/camera_auto_' + Date.now() + '.jpg'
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

    /* ========== 初始化相机（稳健版） ========== */
    async initCamera(mode, facingMode, ownerVm) {
      const box = document.getElementById('cameraBox')
      if (!box) {
        ownerVm.callMethod('onCameraFail', 'cameraBox DOM not found')
        return
      }
      while (box.firstChild) box.removeChild(box.firstChild)
      // 释放旧 objectUrl
      if (this.objectUrl) {
        try { URL.revokeObjectURL(this.objectUrl) } catch (e) {}
        this.objectUrl = null
      }

      const wrap = document.createElement('div')
      wrap.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;overflow:hidden;background:#000;'
      const video = document.createElement('video')
      video.autoplay = true
      video.muted = true
      video.defaultMuted = true
      video.playsInline = true
      video.setAttribute('playsinline', '')
      video.setAttribute('webkit-playsinline', '')
      video.setAttribute('muted', '')
      video.setAttribute('autoplay', '')
      video.controls = false
      video.style.cssText = 'width:100%;height:100%;object-fit:cover;background:#000;'
      wrap.appendChild(video)
      this.videoEl = video

      const overlay = document.createElement('div')
      overlay.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;display:flex;align-items:center;justify-content:center;pointer-events:none;z-index:3;'
      overlay.innerHTML = this.buildSvg(mode)
      wrap.appendChild(overlay)
      box.appendChild(wrap)

      this.facing = facingMode || 'environment'

      const self = this
      const notifyReady = function () {
        if (self.notifiedReady) return
        self.notifiedReady = true
        ownerVm.callMethod('onCameraReady')
      }
      video.addEventListener('loadedmetadata', notifyReady)
      video.addEventListener('playing', notifyReady)
      video.addEventListener('canplay', notifyReady)
      video.addEventListener('error', function (ev) {
        ownerVm.callMethod('onCameraFail', 'video error')
      })

      try {
        await this.startStream(ownerVm)
        // 再次尝试 play（部分 WebView 不自动播）
        try { await video.play() } catch (e) {
          console.warn('[video.play] fail:', e && e.message)
        }
        // 10 秒兜底：videoWidth 还是 0 就判失败
        setTimeout(function () {
          if (!self.notifiedReady && (!video.videoWidth || video.readyState < 2)) {
            ownerVm.callMethod('onCameraFail', 'videoWidth=0 after 10s')
          }
        }, 10000)
      } catch (e) {
        console.error('[initCamera] fail:', e)
        ownerVm.callMethod('onCameraFail', (e && e.message) ? e.message : String(e))
      }
    },

    /* ========== 视频流：多重回退 ========== */
    async startStream(ownerVm) {
      this.stopStream()
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('getUserMedia not supported in this WebView')
      }

      const tries = [
        { video: { facingMode: this.facing, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false },
        { video: { facingMode: { ideal: this.facing } }, audio: false },
        { video: true, audio: false }
      ]
      let lastErr = null
      for (let i = 0; i < tries.length; i++) {
        try {
          this.stream = await navigator.mediaDevices.getUserMedia(tries[i])
          break
        } catch (e) {
          lastErr = e
          this.stream = null
        }
      }
      if (!this.stream) {
        throw lastErr || new Error('getUserMedia returned no stream')
      }

      const video = this.videoEl
      if (!video) throw new Error('video element missing')

      // 优先 srcObject，失败回退 createObjectURL
      let bound = false
      try {
        video.srcObject = this.stream
        bound = true
      } catch (e) {
        console.warn('[srcObject] fail, fallback to createObjectURL:', e && e.message)
      }
      if (!bound) {
        try {
          this.objectUrl = URL.createObjectURL(this.stream)
          video.src = this.objectUrl
          bound = true
        } catch (e) {
          throw new Error('bind stream failed: ' + (e && e.message))
        }
      }
    },

    stopStream() {
      if (this.stream) {
        try { this.stream.getTracks().forEach(function(t) { t.stop() }) } catch (e) {}
        this.stream = null
      }
      if (this.objectUrl) {
        try { URL.revokeObjectURL(this.objectUrl) } catch (e) {}
        this.objectUrl = null
      }
    },

    async switchCamera(ownerVm) {
      this.facing = this.facing === 'environment' ? 'user' : 'environment'
      try {
        await this.startStream(ownerVm)
        try { await this.videoEl.play() } catch (e) {}
      } catch (e) { console.error('switch fail', e) }
    },

    /* ========== 手动快照 ========== */
    takeSnapshot(ownerVm) {
      this.captured = true
      this.stopDetectLoop()
      const video = this.videoEl
      if (!video || !video.videoWidth) {
        ownerVm.callMethod('onCameraFail', 'snapshot but videoWidth=0')
        return
      }
      const canvas = document.createElement('canvas')
      canvas.width = video.videoWidth
      canvas.height = video.videoHeight
      canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height)
      const dataUrl = canvas.toDataURL('image/jpeg', 0.92)
      if (typeof plus !== 'undefined' && plus.nativeObj && plus.nativeObj.Bitmap) {
        const bmpId = 'snap_' + Date.now()
        const bmp = new plus.nativeObj.Bitmap(bmpId)
        bmp.loadBase64Data(dataUrl, function() {
          const fn = '_doc/camera_' + Date.now() + '.jpg'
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
      if (this.videoEl) { try { this.videoEl.srcObject = null } catch (e) {}; this.videoEl = null }
    },

    /* ========== AI 抽帧缩略图 ========== */
    grabAiFrame(ownerVm) {
      try {
        const video = this.videoEl
        if (!video || !video.videoWidth || video.readyState < 2) {
          ownerVm.callMethod('onAiFrame', '')
          return
        }
        let tw = 240, th = 180
        if (video.videoWidth && video.videoHeight) {
          th = Math.round(tw * (video.videoHeight / video.videoWidth))
        }
        const c = document.createElement('canvas')
        c.width = tw
        c.height = th
        c.getContext('2d').drawImage(video, 0, 0, tw, th)
        ownerVm.callMethod('onAiFrame', c.toDataURL('image/jpeg', 0.75))
      } catch (e) {
        ownerVm.callMethod('onAiFrame', '')
      }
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
        + '<path d="M 75,185 C 70,155 92,118 125,102 C 142,94 148,62 160,44 C 174,28 180,74 183,98 L 200,96 Q 320,78 440,96 C 468,102 495,52 515,32 C 520,27 518,65 504,100 C 492,128 486,152 484,172 L 478,305 Q 476,338 468,355 L 452,355 Q 444,338 442,305 L 432,248 Q 365,275 295,275 L 238,305 Q 236,338 228,355 L 212,355 Q 204,338 202,305 L 192,248 C 158,232 122,214 100,200 C 80,190 75,185 75,185 Z" fill="none" stroke="rgba(255,255,255,0.72)" stroke-width="2.5" stroke-dasharray="14 8" stroke-linejoin="round"/>'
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
  background: #000;
}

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
  color: #fff;
  background: rgba(100,100,100,0.7);
}
.detect-init .detect-text { background: rgba(100,100,100,0.7); color: #ccc; }
.detect-empty .detect-text { background: rgba(59,130,246,0.6); }
.detect-blurry .detect-text,
.detect-moving .detect-text { background: rgba(245,158,11,0.7); }
.detect-locking .detect-text { background: rgba(16,185,129,0.8); }
.detect-captured .detect-text { background: rgba(16,185,129,0.95); }

/* AI 徽章 */
.ai-badge-wrap {
  position: fixed;
  top: 270rpx;
  left: 0; right: 0;
  z-index: 21;
  display: flex;
  justify-content: center;
  padding: 0 40rpx;
}
.ai-badge {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 10rpx 24rpx;
  border-radius: 26rpx;
  box-shadow: 0 4rpx 12rpx rgba(0,0,0,0.25);
}
.ai-dot {
  width: 14rpx;
  height: 14rpx;
  border-radius: 7rpx;
  margin-right: 12rpx;
  background: #e5e7eb;
}
.ai-dot-init { background: #dbeafe; }
.ai-dot-ready { background: #a7f3d0; }
.ai-dot-failed { background: #fca5a5; }
.ai-badge-text { font-size: 24rpx; color: #fff; font-weight: 500; }
.ai-badge-init { background: rgba(59,130,246,0.85); }
.ai-badge-idle { background: rgba(16,185,129,0.75); }
.ai-badge-checking { background: rgba(59,130,246,0.85); }
.ai-badge-pet { background: rgba(16,185,129,0.95); }
.ai-badge-empty { background: rgba(245,158,11,0.9); }
.ai-badge-failed { background: rgba(107,114,128,0.92); }

.capture-progress-wrap {
  position: fixed;
  top: 330rpx;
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

.cam-err-wrap {
  position: fixed;
  top: 380rpx;
  left: 40rpx; right: 40rpx;
  z-index: 22;
  display: flex;
  justify-content: center;
}
.cam-err-text {
  font-size: 22rpx;
  color: #fff;
  background: rgba(220,38,38,0.88);
  padding: 8rpx 22rpx;
  border-radius: 20rpx;
  text-align: center;
}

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
.pbtn-retake { background: rgba(255,255,255,0.15); border: 2rpx solid rgba(255,255,255,0.3); }
.pbtn-ok { background: linear-gradient(135deg, #3b82f6, #2563eb); }
.pbtn-text { font-size: 30rpx; font-weight: 600; color: #fff; }
.pbtn-disabled { opacity: 0.5; pointer-events: none; }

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
