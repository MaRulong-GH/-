<template>
  <view class="camera-page">
    <!-- 拍照预览层（组件相机 + 轮廓叠加，系统 chooseImage 无法叠加轮廓） -->
    <view class="camera-stage" v-if="!capturedImage">
      <camera
        id="dogCamera"
        class="camera-live"
        :device-position="devicePosition"
        flash="off"
        resolution="high"
        @error="handleCameraError"
      >
        <!-- 轮廓与引导（叠在实时画面上） -->
        <cover-view class="guide-mask">
          <cover-view class="mode-pill">
            <cover-view class="mode-pill-text">{{ modeLabel }}</cover-view>
          </cover-view>

          <!-- 正面 -->
          <cover-view class="guide-center" :hidden="mode !== 'front'">
            <cover-view class="dog-front-outline">
              <cover-view class="front-head" />
              <cover-view class="front-ear-left" />
              <cover-view class="front-ear-right" />
              <cover-view class="front-eye-left" />
              <cover-view class="front-eye-right" />
              <cover-view class="front-nose" />
            </cover-view>
          </cover-view>

          <!-- 侧面 -->
          <cover-view class="guide-center" :hidden="mode !== 'side'">
            <cover-view class="dog-side-outline">
              <cover-view class="side-body" />
              <cover-view class="side-head" />
              <cover-view class="side-mouth" />
              <cover-view class="side-ear" />
              <cover-view class="side-neck" />
              <cover-view class="side-tail" />
              <cover-view class="side-leg-fl" />
              <cover-view class="side-leg-fr" />
              <cover-view class="side-leg-bl" />
              <cover-view class="side-leg-br" />
            </cover-view>
          </cover-view>

          <!-- 鼻纹 -->
          <cover-view class="guide-center" :hidden="mode !== 'nose'">
            <cover-view class="nose-circle-outer">
              <cover-view class="nose-circle-inner">
                <cover-view class="nose-cross-h" />
                <cover-view class="nose-cross-v" />
              </cover-view>
            </cover-view>
          </cover-view>

          <cover-view class="hint-bar">
            <cover-view class="hint-text">{{ hintMain }}</cover-view>
          </cover-view>
        </cover-view>
      </camera>

      <!-- 原生相机不可用时：提示 + 备用入口（非 cover，盖在 camera 上） -->
      <view class="camera-fallback" v-if="cameraFailed">
        <text class="fallback-title">无法使用内置相机预览</text>
        <text class="fallback-desc">请使用下方按钮打开系统相机或从相册选择</text>
        <view class="fallback-btns">
          <button class="fb-btn primary" @click="openSystemCamera">打开系统相机</button>
          <button class="fb-btn" @click="chooseFromAlbum">从相册选择</button>
        </view>
      </view>

      <!-- 顶部栏（原生层上需 cover，此处用 fixed 盖在 camera 上） -->
      <view class="top-bar-float">
        <view class="top-back" @click="goBack">
          <text class="top-back-text">✕</text>
        </view>
        <text class="top-title">{{ modeLabel }}</text>
        <view class="top-placeholder" />
      </view>

      <!-- 底部控制栏 -->
      <view class="controls-float" v-if="!cameraFailed">
        <view class="control-btn" @click="chooseFromAlbum">
          <text class="btn-icon">🖼</text>
        </view>
        <view class="capture-btn" @click="takePhotoFromComponent">
          <view class="capture-btn-inner" />
        </view>
        <view class="control-btn" @click="switchCamera">
          <text class="btn-icon">🔄</text>
        </view>
      </view>
    </view>

    <!-- 拍完预览 -->
    <view class="preview-area" v-if="capturedImage">
      <image :src="capturedImage" mode="aspectFit" class="preview-image" />
      <view class="preview-actions">
        <view class="preview-btn retake" @click="retake">
          <text class="preview-btn-text">重新拍照</text>
        </view>
        <view class="preview-btn confirm" @click="confirmPhoto">
          <text class="preview-btn-text">使用此照片</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

const mode = ref<'front' | 'side' | 'nose'>('front')
const capturedImage = ref('')
const devicePosition = ref<'back' | 'front'>('back')
const cameraFailed = ref(false)

const modeLabel = computed(() => {
  const labels: Record<string, string> = {
    front: '正面照',
    side: '侧面照',
    nose: '鼻纹照'
  }
  return labels[mode.value] || '拍照'
})

const hintMain = computed(() => {
  if (mode.value === 'front') return '将狗狗对齐轮廓后点击快门'
  if (mode.value === 'side') return '侧身站立，对齐轮廓后拍摄'
  return '对准鼻部中心圆圈后拍摄'
})

const takePhotoFromComponent = () => {
  // 页面仅一个 camera 时可不传 id（与类型定义一致）
  const ctx = uni.createCameraContext()
  ctx.takePhoto({
    quality: 'high',
    success: (res: any) => {
      const path = res.tempImagePath
      if (path) capturedImage.value = path
    },
    fail: (err: any) => {
      console.error('takePhoto fail', err)
      uni.showToast({ title: '拍照失败，请重试', icon: 'none' })
    }
  })
}

const openSystemCamera = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['camera'],
    success: (res) => {
      capturedImage.value = res.tempFilePaths[0]
    },
    fail: (err: any) => {
      if (err?.errMsg && !err.errMsg.includes('cancel')) {
        uni.showToast({ title: '无法打开相机', icon: 'none' })
      }
    }
  })
}

const chooseFromAlbum = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album'],
    success: (res) => {
      capturedImage.value = res.tempFilePaths[0]
    },
    fail: (err: any) => {
      if (err?.errMsg && !err.errMsg.includes('cancel')) {
        uni.showToast({ title: '选择失败', icon: 'none' })
      }
    }
  })
}

const switchCamera = () => {
  devicePosition.value = devicePosition.value === 'back' ? 'front' : 'back'
}

const handleCameraError = (e: any) => {
  console.error('camera error', e)
  cameraFailed.value = true
  uni.showToast({ title: '相机预览不可用', icon: 'none' })
}

const retake = () => {
  capturedImage.value = ''
  cameraFailed.value = false
}

const confirmPhoto = () => {
  uni.$emit('cameraCapture', {
    mode: mode.value,
    imagePath: capturedImage.value
  })
  setTimeout(() => {
    uni.navigateBack()
  }, 100)
}

const goBack = () => {
  uni.navigateBack()
}

onLoad((options) => {
  if (options?.mode) {
    mode.value = options.mode as 'front' | 'side' | 'nose'
  }
})
</script>

<style scoped>
.camera-page {
  min-height: 100vh;
  background: #000000;
  display: flex;
  flex-direction: column;
}

.camera-stage {
  position: relative;
  width: 100%;
  flex: 1;
  min-height: 100vh;
}

/* 相机必须明确高度，避免黑屏 */
.camera-live {
  width: 100%;
  height: 100vh;
  display: block;
}

/* cover-view 在 camera 内：用 cover-view 才能叠在预览上 */
.guide-mask {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.mode-pill {
  position: absolute;
  top: 100rpx;
  left: 0;
  right: 0;
  display: flex;
  justify-content: center;
  align-items: center;
}

.mode-pill-text {
  background-color: rgba(0, 0, 0, 0.55);
  color: #ffffff;
  font-size: 28rpx;
  padding: 12rpx 36rpx;
  border-radius: 30rpx;
}

.guide-center {
  position: absolute;
  left: 0;
  right: 0;
  top: 50%;
  transform: translateY(-48%);
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  height: 480rpx;
}

.hint-bar {
  position: absolute;
  left: 40rpx;
  right: 40rpx;
  bottom: 280rpx;
  display: flex;
  justify-content: center;
}

.hint-text {
  color: #ffffff;
  font-size: 26rpx;
  text-align: center;
  background-color: rgba(0, 0, 0, 0.45);
  padding: 16rpx 24rpx;
  border-radius: 12rpx;
}

/* ===== 正面轮廓（cover-view 仅支持部分样式） ===== */
.dog-front-outline {
  position: relative;
  width: 500rpx;
  height: 440rpx;
}

.front-head {
  position: absolute;
  width: 300rpx;
  height: 340rpx;
  left: 100rpx;
  top: 40rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.75);
  border-radius: 50%;
}

.front-ear-left {
  position: absolute;
  width: 90rpx;
  height: 120rpx;
  left: 70rpx;
  top: 0;
  border: 3rpx dashed rgba(255, 255, 255, 0.5);
  border-radius: 50%;
}

.front-ear-right {
  position: absolute;
  width: 90rpx;
  height: 120rpx;
  right: 70rpx;
  top: 0;
  border: 3rpx dashed rgba(255, 255, 255, 0.5);
  border-radius: 50%;
}

.front-eye-left {
  position: absolute;
  width: 44rpx;
  height: 36rpx;
  left: 170rpx;
  top: 200rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.45);
  border-radius: 50%;
}

.front-eye-right {
  position: absolute;
  width: 44rpx;
  height: 36rpx;
  right: 170rpx;
  top: 200rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.45);
  border-radius: 50%;
}

.front-nose {
  position: absolute;
  width: 56rpx;
  height: 46rpx;
  left: 222rpx;
  top: 290rpx;
  border: 4rpx dashed rgba(16, 185, 129, 0.9);
  border-radius: 40%;
}

/* ===== 侧面轮廓 ===== */
.dog-side-outline {
  position: relative;
  width: 520rpx;
  height: 400rpx;
}

.side-body {
  position: absolute;
  width: 260rpx;
  height: 170rpx;
  left: 130rpx;
  top: 140rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.65);
  border-radius: 45%;
}

.side-head {
  position: absolute;
  width: 130rpx;
  height: 125rpx;
  left: 80rpx;
  top: 60rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.75);
  border-radius: 50%;
}

.side-mouth {
  position: absolute;
  width: 65rpx;
  height: 48rpx;
  left: 40rpx;
  top: 130rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.45);
  border-radius: 40%;
}

.side-ear {
  position: absolute;
  width: 55rpx;
  height: 85rpx;
  left: 135rpx;
  top: 20rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.5);
  border-radius: 50%;
}

.side-neck {
  position: absolute;
  width: 70rpx;
  height: 70rpx;
  left: 155rpx;
  top: 100rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 30%;
}

.side-tail {
  position: absolute;
  width: 55rpx;
  height: 100rpx;
  right: 70rpx;
  top: 50rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.45);
  border-radius: 50%;
}

.side-leg-fl {
  position: absolute;
  width: 32rpx;
  height: 120rpx;
  left: 200rpx;
  bottom: 20rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.45);
  border-radius: 16rpx;
}

.side-leg-fr {
  position: absolute;
  width: 32rpx;
  height: 120rpx;
  left: 242rpx;
  bottom: 20rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 16rpx;
}

.side-leg-bl {
  position: absolute;
  width: 36rpx;
  height: 110rpx;
  right: 150rpx;
  bottom: 20rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.45);
  border-radius: 16rpx;
}

.side-leg-br {
  position: absolute;
  width: 36rpx;
  height: 110rpx;
  right: 115rpx;
  bottom: 20rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 16rpx;
}

/* ===== 鼻纹 ===== */
.nose-circle-outer {
  width: 340rpx;
  height: 340rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.6);
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
}

.nose-circle-inner {
  width: 190rpx;
  height: 190rpx;
  border: 4rpx solid rgba(16, 185, 129, 0.85);
  border-radius: 50%;
  position: relative;
}

.nose-cross-h {
  position: absolute;
  width: 100%;
  height: 2rpx;
  top: 50%;
  left: 0;
  background-color: rgba(16, 185, 129, 0.5);
}

.nose-cross-v {
  position: absolute;
  width: 2rpx;
  height: 100%;
  left: 50%;
  top: 0;
  background-color: rgba(16, 185, 129, 0.5);
}

/* 顶部悬浮 */
.top-bar-float {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 60rpx 30rpx 20rpx;
  pointer-events: auto;
}

.top-back {
  width: 72rpx;
  height: 72rpx;
  background: rgba(0, 0, 0, 0.45);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.top-back-text {
  font-size: 32rpx;
  color: #ffffff;
}

.top-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #ffffff;
  text-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.8);
}

.top-placeholder {
  width: 72rpx;
}

/* 底部控制 */
.controls-float {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 20;
  height: 220rpx;
  background: rgba(0, 0, 0, 0.75);
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 0 60rpx 50rpx;
}

.control-btn {
  width: 88rpx;
  height: 88rpx;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-icon {
  font-size: 40rpx;
  color: #ffffff;
}

.capture-btn {
  width: 140rpx;
  height: 140rpx;
  background: rgba(255, 255, 255, 0.35);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.capture-btn-inner {
  width: 110rpx;
  height: 110rpx;
  background: #ffffff;
  border-radius: 50%;
}

/* 降级层 */
.camera-fallback {
  position: absolute;
  left: 0;
  right: 0;
  top: 200rpx;
  bottom: 260rpx;
  padding: 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 30;
  background: rgba(26, 26, 46, 0.95);
}

.fallback-title {
  font-size: 32rpx;
  color: #ffffff;
  font-weight: 600;
  margin-bottom: 16rpx;
}

.fallback-desc {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.7);
  text-align: center;
  margin-bottom: 40rpx;
}

.fallback-btns {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
  width: 100%;
}

.fb-btn {
  height: 88rpx;
  line-height: 88rpx;
  border-radius: 44rpx;
  font-size: 30rpx;
  background: rgba(255, 255, 255, 0.15);
  color: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.3);
}

.fb-btn.primary {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border: none;
}

/* 预览 */
.preview-area {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #000000;
  z-index: 100;
  display: flex;
  flex-direction: column;
}

.preview-image {
  flex: 1;
  width: 100%;
}

.preview-actions {
  display: flex;
  gap: 24rpx;
  padding: 30rpx 40rpx 80rpx;
  background: rgba(0, 0, 0, 0.85);
}

.preview-btn {
  flex: 1;
  height: 96rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 48rpx;
}

.preview-btn.retake {
  background: rgba(255, 255, 255, 0.15);
  border: 2rpx solid rgba(255, 255, 255, 0.3);
}

.preview-btn.confirm {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
}

.preview-btn-text {
  font-size: 30rpx;
  font-weight: 600;
  color: #ffffff;
}
</style>
