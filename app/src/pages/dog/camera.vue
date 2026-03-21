<template>
  <view class="camera-page">
    <view class="camera-stage" v-if="!capturedImage">
      <!-- 相机预览（不放任何子节点，避免 cover-view 兼容问题） -->
      <camera
        id="dogCamera"
        class="camera-live"
        :device-position="devicePosition"
        flash="off"
        @error="handleCameraError"
      />

      <!-- 轮廓引导层（普通 view，绝对定位叠在 camera 上方） -->
      <view class="guide-overlay">
        <!-- 模式标签 -->
        <view class="mode-pill">
          <text class="mode-pill-text">{{ modeLabel }}</text>
        </view>

        <!-- 正面轮廓 -->
        <view class="guide-center" v-show="mode === 'front'">
          <view class="dog-front-outline">
            <view class="front-head"></view>
            <view class="front-ear-left"></view>
            <view class="front-ear-right"></view>
            <view class="front-eye-left"></view>
            <view class="front-eye-right"></view>
            <view class="front-nose"></view>
          </view>
        </view>

        <!-- 侧面轮廓 -->
        <view class="guide-center" v-show="mode === 'side'">
          <view class="dog-side-outline">
            <view class="side-body"></view>
            <view class="side-head"></view>
            <view class="side-mouth"></view>
            <view class="side-ear"></view>
            <view class="side-neck"></view>
            <view class="side-tail"></view>
            <view class="side-leg-fl"></view>
            <view class="side-leg-fr"></view>
            <view class="side-leg-bl"></view>
            <view class="side-leg-br"></view>
          </view>
        </view>

        <!-- 鼻纹轮廓 -->
        <view class="guide-center" v-show="mode === 'nose'">
          <view class="nose-circle-outer">
            <view class="nose-circle-inner">
              <view class="nose-cross-h"></view>
              <view class="nose-cross-v"></view>
            </view>
          </view>
        </view>

        <!-- 底部提示 -->
        <view class="hint-bar">
          <text class="hint-text">{{ hintMain }}</text>
        </view>
      </view>

      <!-- 降级提示（相机不可用时） -->
      <view class="camera-fallback" v-if="cameraFailed">
        <text class="fallback-title">相机预览不可用</text>
        <text class="fallback-desc">请使用下方按钮打开系统相机或从相册选择</text>
        <view class="fallback-btns">
          <button class="fb-btn primary" @click="openSystemCamera">打开系统相机</button>
          <button class="fb-btn" @click="chooseFromAlbum">从相册选择</button>
        </view>
      </view>

      <!-- 顶部栏 -->
      <view class="top-bar-float">
        <view class="top-back" @click="goBack">
          <text class="top-back-text">✕</text>
        </view>
        <text class="top-title">{{ modeLabel }}</text>
        <view class="top-placeholder"></view>
      </view>

      <!-- 底部控制栏 -->
      <view class="controls-float" v-if="!cameraFailed">
        <view class="control-btn" @click="chooseFromAlbum">
          <text class="btn-icon">🖼</text>
        </view>
        <view class="capture-btn" @click="takePhotoFromCamera">
          <view class="capture-btn-inner"></view>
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
  const map: Record<string, string> = { front: '正面照', side: '侧面照', nose: '鼻纹照' }
  return map[mode.value] || '拍照'
})

const hintMain = computed(() => {
  if (mode.value === 'front') return '将狗狗对齐轮廓后点击快门'
  if (mode.value === 'side') return '侧身站立，对齐轮廓后拍摄'
  return '对准鼻部中心圆圈后拍摄'
})

const takePhotoFromCamera = () => {
  try {
    const ctx = uni.createCameraContext()
    ctx.takePhoto({
      quality: 'high',
      success: (res: any) => {
        if (res.tempImagePath) {
          capturedImage.value = res.tempImagePath
        }
      },
      fail: () => {
        openSystemCamera()
      }
    })
  } catch (e) {
    openSystemCamera()
  }
}

const openSystemCamera = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['camera'],
    success: (res) => { capturedImage.value = res.tempFilePaths[0] },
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
    success: (res) => { capturedImage.value = res.tempFilePaths[0] },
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

const handleCameraError = () => {
  cameraFailed.value = true
}

const retake = () => {
  capturedImage.value = ''
  cameraFailed.value = false
}

const confirmPhoto = () => {
  uni.$emit('cameraCapture', { mode: mode.value, imagePath: capturedImage.value })
  setTimeout(() => { uni.navigateBack() }, 100)
}

const goBack = () => { uni.navigateBack() }

onLoad((options) => {
  if (options?.mode) {
    mode.value = options.mode as 'front' | 'side' | 'nose'
  }
})
</script>

<style scoped>
.camera-page {
  min-height: 100vh;
  background: #000;
  display: flex;
  flex-direction: column;
}

.camera-stage {
  position: relative;
  width: 100%;
  height: 100vh;
}

.camera-live {
  width: 100%;
  height: 100vh;
}

/* 轮廓引导层（兄弟节点，绝对定位叠在 camera 上） */
.guide-overlay {
  position: absolute;
  left: 0;
  top: 0;
  right: 0;
  bottom: 0;
  z-index: 10;
  pointer-events: none;
}

.mode-pill {
  position: absolute;
  top: 110rpx;
  left: 0;
  right: 0;
  display: flex;
  justify-content: center;
}

.mode-pill-text {
  background: rgba(0, 0, 0, 0.55);
  color: #fff;
  font-size: 28rpx;
  padding: 10rpx 36rpx;
  border-radius: 30rpx;
}

.guide-center {
  position: absolute;
  left: 0;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  justify-content: center;
  align-items: center;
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
  color: #fff;
  font-size: 26rpx;
  background: rgba(0, 0, 0, 0.45);
  padding: 14rpx 24rpx;
  border-radius: 12rpx;
}

/* ===== 正面轮廓 ===== */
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

/* ===== 鼻纹轮廓 ===== */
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
  background: rgba(16, 185, 129, 0.5);
}

.nose-cross-v {
  position: absolute;
  width: 2rpx;
  height: 100%;
  left: 50%;
  top: 0;
  background: rgba(16, 185, 129, 0.5);
}

/* 顶部悬浮栏 */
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
  color: #fff;
}

.top-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #fff;
  text-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.8);
}

.top-placeholder {
  width: 72rpx;
}

/* 底部控制栏 */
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
  color: #fff;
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

/* 降级提示 */
.camera-fallback {
  position: absolute;
  left: 0;
  right: 0;
  top: 200rpx;
  bottom: 260rpx;
  z-index: 30;
  padding: 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.92);
}

.fallback-title {
  font-size: 32rpx;
  color: #fff;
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
  color: #fff;
  border: 2rpx solid rgba(255, 255, 255, 0.3);
}

.fb-btn.primary {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border: none;
}

/* 拍完预览 */
.preview-area {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #000;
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
  color: #fff;
}
</style>
