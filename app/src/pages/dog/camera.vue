<template>
  <view class="camera-page">
    <!-- 顶部模式提示 -->
    <view class="mode-indicator">
      <text class="mode-label">{{ modeLabel }}</text>
    </view>

    <!-- 相机预览区域 -->
    <camera
      id="dogCamera"
      class="camera-view"
      :device-position="devicePosition"
      flash="off"
      @error="handleCameraError"
    >
      <!-- ===== 正面照引导 ===== -->
      <view class="guide-overlay" v-if="mode === 'front'">
        <view class="guide-container front-guide">
          <!-- 狗头正面轮廓（虚线） -->
          <view class="dog-front-outline">
            <view class="front-head"></view>
            <view class="front-ear-left"></view>
            <view class="front-ear-right"></view>
            <view class="front-eye-left"></view>
            <view class="front-eye-right"></view>
            <view class="front-nose"></view>
          </view>
        </view>
        <view class="guide-text">
          <text class="guide-main">请将狗狗正面对准轮廓</text>
          <text class="guide-sub">确保五官清晰可见</text>
        </view>
      </view>

      <!-- ===== 侧面照引导 ===== -->
      <view class="guide-overlay" v-if="mode === 'side'">
        <view class="guide-container side-guide">
          <!-- 狗狗侧面轮廓（虚线） -->
          <view class="dog-side-outline">
            <view class="side-body"></view>
            <view class="side-head"></view>
            <view class="side-tail"></view>
            <view class="side-leg-front"></view>
            <view class="side-leg-back"></view>
          </view>
        </view>
        <view class="guide-text">
          <text class="guide-main">请拍摄狗狗侧面</text>
          <text class="guide-sub">展示完整体型轮廓</text>
        </view>
      </view>

      <!-- ===== 鼻纹照引导 ===== -->
      <view class="guide-overlay" v-if="mode === 'nose'">
        <view class="guide-container nose-guide">
          <!-- 鼻部特写引导圆 -->
          <view class="nose-circle-outer">
            <view class="nose-circle-inner">
              <view class="nose-cross-h"></view>
              <view class="nose-cross-v"></view>
            </view>
          </view>
        </view>
        <view class="guide-text">
          <text class="guide-main">请近距离拍摄鼻部</text>
          <text class="guide-sub nose-hint">将鼻子对准中心圆圈，保持 10-15cm 距离</text>
        </view>
      </view>
    </camera>

    <!-- 底部控制栏 -->
    <view class="controls">
      <view class="control-btn back-btn" @click="goBack">
        <text class="btn-icon">✕</text>
      </view>
      <view class="capture-btn" @click="takePhoto">
        <view class="capture-btn-inner"></view>
      </view>
      <view class="control-btn switch-btn" @click="switchCamera">
        <text class="btn-icon">🔄</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

const mode = ref<'front' | 'side' | 'nose'>('front')
const cameraRef = ref<any>(null)
const devicePosition = ref<'back' | 'front'>('back')

const modeLabel = computed(() => {
  const labels: Record<string, string> = {
    front: '📷 正面照',
    side: '📸 侧面照',
    nose: '🔍 鼻纹照'
  }
  return labels[mode.value] || '拍照'
})

const takePhoto = () => {
  const ctx = (uni.createCameraContext as any)('dogCamera')
  ctx.takePhoto({
    quality: 'high',
    success: (res: any) => {
      uni.$emit('cameraCapture', {
        mode: mode.value,
        imagePath: res.tempImagePath
      })
      setTimeout(() => { uni.navigateBack() }, 100)
    },
    fail: (err: any) => {
      console.error('拍照失败:', err)
      uni.showToast({ title: '拍照失败，请重试', icon: 'none' })
    }
  })
}

const switchCamera = () => {
  devicePosition.value = devicePosition.value === 'back' ? 'front' : 'back'
}

const handleCameraError = (err: any) => {
  console.error('相机错误:', err)
  uni.showModal({
    title: '相机无法使用',
    content: '请检查相机权限或尝试从相册选择照片',
    confirmText: '从相册选择',
    success: (res) => {
      if (res.confirm) { chooseFromAlbum() } else { uni.navigateBack() }
    }
  })
}

const chooseFromAlbum = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album'],
    success: (res) => {
      uni.$emit('cameraCapture', { mode: mode.value, imagePath: res.tempFilePaths[0] })
      uni.navigateBack()
    }
  })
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
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #000000;
  display: flex;
  flex-direction: column;
}

/* 顶部模式提示条 */
.mode-indicator {
  position: absolute;
  top: 80rpx;
  left: 0;
  right: 0;
  z-index: 20;
  display: flex;
  justify-content: center;
}

.mode-label {
  background: rgba(0, 0, 0, 0.6);
  color: #ffffff;
  font-size: 28rpx;
  font-weight: 600;
  padding: 12rpx 40rpx;
  border-radius: 30rpx;
}

.camera-view {
  flex: 1;
  width: 100%;
  position: relative;
}

/* ===== 通用引导层 ===== */
.guide-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  pointer-events: none;
  z-index: 10;
}

.guide-container {
  display: flex;
  align-items: center;
  justify-content: center;
}

.guide-text {
  position: absolute;
  bottom: 60rpx;
  left: 0;
  right: 0;
  text-align: center;
  padding: 0 40rpx;
}

.guide-main {
  display: block;
  font-size: 32rpx;
  color: #ffffff;
  font-weight: 600;
  margin-bottom: 12rpx;
  text-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.8);
}

.guide-sub {
  display: block;
  font-size: 24rpx;
  color: rgba(255, 255, 255, 0.8);
  text-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.8);
}

/* ===== 正面照引导 ===== */
.front-guide {
  width: 500rpx;
  height: 560rpx;
  position: relative;
}

.dog-front-outline {
  width: 100%;
  height: 100%;
  position: relative;
}

.front-head {
  position: absolute;
  width: 320rpx;
  height: 360rpx;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -40%);
  border: 4rpx dashed rgba(255, 255, 255, 0.7);
  border-radius: 50% 50% 45% 45%;
}

.front-ear-left {
  position: absolute;
  width: 100rpx;
  height: 140rpx;
  left: 60rpx;
  top: 20rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.5);
  border-radius: 50% 50% 30% 30%;
  transform: rotate(-20deg);
}

.front-ear-right {
  position: absolute;
  width: 100rpx;
  height: 140rpx;
  right: 60rpx;
  top: 20rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.5);
  border-radius: 50% 50% 30% 30%;
  transform: rotate(20deg);
}

.front-eye-left {
  position: absolute;
  width: 50rpx;
  height: 40rpx;
  left: 150rpx;
  top: 220rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.4);
  border-radius: 50%;
}

.front-eye-right {
  position: absolute;
  width: 50rpx;
  height: 40rpx;
  right: 150rpx;
  top: 220rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.4);
  border-radius: 50%;
}

.front-nose {
  position: absolute;
  width: 60rpx;
  height: 50rpx;
  left: 50%;
  top: 320rpx;
  transform: translateX(-50%);
  border: 4rpx dashed rgba(16, 185, 129, 0.8);
  border-radius: 40% 40% 50% 50%;
}

/* ===== 侧面照引导 ===== */
.side-guide {
  width: 600rpx;
  height: 440rpx;
  position: relative;
}

.dog-side-outline {
  width: 100%;
  height: 100%;
  position: relative;
}

.side-body {
  position: absolute;
  width: 360rpx;
  height: 200rpx;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -30%);
  border: 4rpx dashed rgba(255, 255, 255, 0.6);
  border-radius: 40% 30% 30% 40%;
}

.side-head {
  position: absolute;
  width: 160rpx;
  height: 160rpx;
  left: 40rpx;
  top: 50rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.7);
  border-radius: 50% 40% 40% 50%;
}

.side-tail {
  position: absolute;
  width: 80rpx;
  height: 120rpx;
  right: 40rpx;
  top: 40rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.4);
  border-radius: 50%;
  transform: rotate(30deg);
}

.side-leg-front {
  position: absolute;
  width: 50rpx;
  height: 140rpx;
  left: 180rpx;
  bottom: 20rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.4);
  border-radius: 30rpx;
}

.side-leg-back {
  position: absolute;
  width: 50rpx;
  height: 140rpx;
  right: 140rpx;
  bottom: 20rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.4);
  border-radius: 30rpx;
}

/* ===== 鼻纹照引导 ===== */
.nose-guide {
  width: 400rpx;
  height: 400rpx;
  position: relative;
}

.nose-circle-outer {
  width: 360rpx;
  height: 360rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.6);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nose-circle-inner {
  width: 200rpx;
  height: 200rpx;
  border: 4rpx solid rgba(16, 185, 129, 0.8);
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

.nose-hint {
  color: #10b981 !important;
}

/* ===== 控制栏 ===== */
.controls {
  height: 200rpx;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 0 60rpx;
}

.control-btn {
  width: 80rpx;
  height: 80rpx;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-icon {
  font-size: 36rpx;
  color: #ffffff;
}

.capture-btn {
  width: 140rpx;
  height: 140rpx;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.capture-btn:active {
  transform: scale(0.95);
}

.capture-btn-inner {
  width: 110rpx;
  height: 110rpx;
  background: #ffffff;
  border-radius: 50%;
}
</style>
