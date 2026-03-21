<template>
  <!--
    不使用 <camera> 组件：App 真机 Vue3 + webview 下原生 camera 与 Vue DOM 冲突，
    会报 appendChild 错误。轮廓引导 + 系统相机(chooseImage) 是唯一稳定方案。
  -->
  <view class="camera-page">
    <view class="camera-stage" v-if="!capturedImage">
      <!-- 取景区占位（深色背景 + 轮廓，模拟取景框） -->
      <view class="preview-placeholder">
        <view class="guide-overlay">
          <view class="mode-pill">
            <text class="mode-pill-text">{{ modeLabel }}</text>
          </view>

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

          <view class="guide-center" v-show="mode === 'nose'">
            <view class="nose-circle-outer">
              <view class="nose-circle-inner">
                <view class="nose-cross-h"></view>
                <view class="nose-cross-v"></view>
              </view>
            </view>
          </view>

          <view class="hint-bar">
            <text class="hint-text">{{ hintMain }}</text>
          </view>
        </view>
      </view>

      <view class="top-bar-float">
        <view class="top-back" @click="goBack">
          <text class="top-back-text">✕</text>
        </view>
        <text class="top-title">{{ modeLabel }}</text>
        <view class="top-placeholder"></view>
      </view>

      <view class="controls-float">
        <view class="control-btn" @click="chooseFromAlbum">
          <text class="btn-icon">🖼</text>
        </view>
        <view class="capture-btn" @click="openSystemCamera">
          <view class="capture-btn-inner"></view>
        </view>
        <view class="control-btn placeholder-side"></view>
      </view>
    </view>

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
import { onLoad, onShow } from '@dcloudio/uni-app'

const mode = ref<'front' | 'side' | 'nose'>('front')
const capturedImage = ref('')
const autoLaunching = ref(false)
let hasTriedAutoOpen = false

const modeLabel = computed(() => {
  const map: Record<string, string> = { front: '正面照', side: '侧面照', nose: '鼻纹照' }
  return map[mode.value] || '拍照'
})

const hintMain = computed(() => {
  if (autoLaunching.value) return '正在打开相机...'
  if (mode.value === 'front') return '对齐虚线轮廓后，系统相机会自动打开进行拍摄'
  if (mode.value === 'side') return '对齐侧面轮廓后，系统相机会自动打开进行拍摄'
  return '对准鼻部圆圈后，系统相机会自动打开进行拍摄'
})

const openSystemCamera = () => {
  if (autoLaunching.value) return
  autoLaunching.value = true
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['camera'],
    success: (res) => {
      capturedImage.value = res.tempFilePaths[0]
      autoLaunching.value = false
    },
    fail: (err: any) => {
      autoLaunching.value = false
      if (err?.errMsg && !err.errMsg.includes('cancel')) {
        uni.showToast({ title: '无法打开相机，请检查权限', icon: 'none' })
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

const retake = () => {
  capturedImage.value = ''
  autoLaunching.value = false
  hasTriedAutoOpen = false
  setTimeout(() => {
    openSystemCamera()
  }, 150)
}

const confirmPhoto = () => {
  uni.$emit('cameraCapture', { mode: mode.value, imagePath: capturedImage.value })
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

// 进入页面后自动打开相机，避免出现“只有轮廓黑屏，需要再点一次才打开”的体验
// 注意：系统相机界面无法叠加自定义轮廓，这是平台限制
onShow(() => {
  if (capturedImage.value) return
  if (hasTriedAutoOpen) return
  hasTriedAutoOpen = true
  // 让用户看到轮廓后再唤起相机
  setTimeout(() => {
    openSystemCamera()
  }, 150)
})
</script>

<style scoped>
.camera-page {
  min-height: 100vh;
  background: #0f0f1a;
  display: flex;
  flex-direction: column;
}

.camera-stage {
  position: relative;
  width: 100%;
  min-height: 100vh;
}

.preview-placeholder {
  width: 100%;
  height: 100vh;
  background: linear-gradient(180deg, #1a1a2e 0%, #0a0a12 100%);
  position: relative;
}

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
  text-align: center;
}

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

.control-btn.placeholder-side {
  opacity: 0;
  pointer-events: none;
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
