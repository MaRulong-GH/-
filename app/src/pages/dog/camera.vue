<template>
  <view class="camera-page">
    <!-- ========== 实时取景 + 轮廓引导 ========== -->
    <view v-if="!capturedImage" class="camera-stage">
      <!-- renderjs 注入 video + SVG 的容器 -->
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
      <view class="preview-bar">
        <view class="pbtn pbtn-retake" @click="retake">
          <text class="pbtn-text">重新拍照</text>
        </view>
        <view class="pbtn pbtn-ok" @click="confirmPhoto">
          <text class="pbtn-text">使用此照片</text>
        </view>
      </view>
    </view>
  </view>
</template>

<!-- ===================== 逻辑层 ===================== -->
<script>
export default {
  data() {
    return {
      mode: 'front',
      capturedImage: '',
      cameraReady: false,
      facing: 'environment',
      cameraCmd: null,
      failTimer: null,
      releasingSystemCam: false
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
    }
  },
  onLoad(options) {
    if (options && options.mode) this.mode = options.mode
  },
  onReady() {
    this.initCamera()
  },
  onUnload() {
    clearTimeout(this.failTimer)
    this.cameraCmd = { action: 'stop', ts: Date.now() }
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
      }, 3000)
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
    doCapture() {
      if (this.cameraReady) {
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
      // 如果渲染层已经打开过 getUserMedia，必须先释放，否则系统相机会拿不到摄像头
      if (this.releasingSystemCam) return
      this.releasingSystemCam = true
      clearTimeout(this.failTimer)

      // 通知 renderjs 停掉视频流（释放摄像头）
      this.cameraCmd = { action: 'stop', ts: Date.now() }

      // 不要延时：部分端要求 chooseImage 必须在“点击手势”链路内触发
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['camera'],
        success: (res) => {
          this.capturedImage = res.tempFilePaths[0]
          this.releasingSystemCam = false
        },
        fail: (err) => {
          this.releasingSystemCam = false
          if (err && err.errMsg && !err.errMsg.includes('cancel')) {
            uni.showToast({ title: '无法打开相机', icon: 'none' })
          }
        },
        complete: () => {
          this.releasingSystemCam = false
        }
      })
    },
    chooseFromAlbum() {
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album'],
        success: (res) => { this.capturedImage = res.tempFilePaths[0] }
      })
    },
    retake() {
      this.capturedImage = ''
      this.cameraReady = false
      this.$nextTick(() => this.initCamera())
    },
    confirmPhoto() {
      uni.$emit('cameraCapture', { mode: this.mode, imagePath: this.capturedImage })
      setTimeout(() => uni.navigateBack(), 100)
    },
    goBack() {
      uni.navigateBack()
    }
  }
}
</script>

<!-- ===================== 渲染层 (renderjs — 仅 App / H5 生效) ===================== -->
<script module="cam" lang="renderjs">
export default {
  data() {
    return {
      videoEl: null,
      stream: null,
      facing: 'environment'
    }
  },
  methods: {
    /* ---------- 命令分发 ---------- */
    async onCmd(cmd, _old, ownerVm) {
      if (!cmd) return
      try {
        if (cmd.action === 'init')     await this.initCamera(cmd.mode, cmd.facingMode, ownerVm)
        if (cmd.action === 'snapshot') this.takeSnapshot(ownerVm)
        if (cmd.action === 'switch')   await this.switchCamera(ownerVm)
        if (cmd.action === 'stop')     this.stopAll()
      } catch (e) {
        console.error('[cam renderjs]', e)
      }
    },

    /* ---------- 初始化相机 ---------- */
    async initCamera(mode, facingMode, ownerVm) {
      const box = document.getElementById('cameraBox')
      if (!box) return

      while (box.firstChild) box.removeChild(box.firstChild)

      const wrap = document.createElement('div')
      wrap.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;overflow:hidden;background:#000;'

      // video
      const video = document.createElement('video')
      video.autoplay = true
      video.setAttribute('playsinline', '')
      video.setAttribute('webkit-playsinline', '')
      video.muted = true
      video.style.cssText = 'width:100%;height:100%;object-fit:cover;'
      wrap.appendChild(video)
      this.videoEl = video

      // SVG 轮廓叠加层
      const overlay = document.createElement('div')
      overlay.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;display:flex;align-items:center;justify-content:center;pointer-events:none;'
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

    /* ---------- 开启视频流 ---------- */
    async startStream() {
      this.stopStream()
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('getUserMedia not supported')
      }
      this.stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: this.facing, width: { ideal: 1920 }, height: { ideal: 1080 } },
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

    /* ---------- 切换前后摄像头 ---------- */
    async switchCamera(ownerVm) {
      this.facing = this.facing === 'environment' ? 'user' : 'environment'
      try { await this.startStream() } catch (e) { console.error('switch fail', e) }
    },

    /* ---------- 快照 ---------- */
    takeSnapshot(ownerVm) {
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

      // App 端保存为临时文件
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

/* renderjs 注入 video+SVG 的容器 */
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
</style>
