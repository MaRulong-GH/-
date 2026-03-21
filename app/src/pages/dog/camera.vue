<template>
  <view class="camera-page">
    <!-- 顶部标题 -->
    <view class="top-bar">
      <view class="top-back" @click="goBack">
        <text class="top-back-text">✕</text>
      </view>
      <text class="top-title">{{ modeLabel }}</text>
      <view class="top-placeholder"></view>
    </view>

    <!-- 拍照引导（仅在没有拍到照片时显示） -->
    <view class="guide-area" v-if="!capturedImage">
      <!-- 正面照引导 -->
      <view class="guide-illustration" v-if="mode === 'front'">
        <view class="dog-front-outline">
          <view class="front-head"></view>
          <view class="front-ear-left"></view>
          <view class="front-ear-right"></view>
          <view class="front-eye-left"></view>
          <view class="front-eye-right"></view>
          <view class="front-nose"></view>
        </view>
      </view>

      <!-- 侧面照引导 -->
      <view class="guide-illustration" v-if="mode === 'side'">
        <view class="dog-side-outline">
          <!-- 身体主体 -->
          <view class="side-body"></view>
          <!-- 头部 -->
          <view class="side-head"></view>
          <!-- 嘴巴 -->
          <view class="side-mouth"></view>
          <!-- 耳朵 -->
          <view class="side-ear"></view>
          <!-- 尾巴 -->
          <view class="side-tail"></view>
          <!-- 前腿 -->
          <view class="side-leg-fl"></view>
          <view class="side-leg-fr"></view>
          <!-- 后腿 -->
          <view class="side-leg-bl"></view>
          <view class="side-leg-br"></view>
          <!-- 颈部连接 -->
          <view class="side-neck"></view>
        </view>
      </view>

      <!-- 鼻纹照引导 -->
      <view class="guide-illustration" v-if="mode === 'nose'">
        <view class="nose-circle-outer">
          <view class="nose-circle-inner">
            <view class="nose-cross-h"></view>
            <view class="nose-cross-v"></view>
          </view>
        </view>
      </view>

      <!-- 提示文字 -->
      <view class="guide-tips">
        <text class="guide-main" v-if="mode === 'front'">请拍摄狗狗的正面照</text>
        <text class="guide-main" v-else-if="mode === 'side'">请拍摄狗狗的侧面照</text>
        <text class="guide-main" v-else>请近距离拍摄狗狗鼻部</text>

        <view class="tip-list">
          <text class="tip-item" v-if="mode === 'front'">· 确保狗狗正面朝向镜头，五官清晰可见</text>
          <text class="tip-item" v-if="mode === 'front'">· 光线充足，避免逆光或过暗</text>
          <text class="tip-item" v-if="mode === 'front'">· 尽量让狗狗保持静止</text>

          <text class="tip-item" v-if="mode === 'side'">· 展示狗狗完整的侧面体型轮廓</text>
          <text class="tip-item" v-if="mode === 'side'">· 包含头部、身体和四肢</text>
          <text class="tip-item" v-if="mode === 'side'">· 保持适当距离，避免裁切</text>

          <text class="tip-item" v-if="mode === 'nose'">· 将镜头对准鼻子，保持 10~15cm 距离</text>
          <text class="tip-item" v-if="mode === 'nose'">· 确保鼻纹纹理清晰可见</text>
          <text class="tip-item" v-if="mode === 'nose'">· 避免鼻子反光或模糊</text>
        </view>
      </view>

      <!-- 底部操作按钮 -->
      <view class="bottom-actions">
        <view class="action-btn camera-action" @click="takePhoto">
          <view class="camera-icon-circle">
            <text class="camera-icon-text">📷</text>
          </view>
          <text class="action-label">拍照</text>
        </view>
        <view class="action-btn album-action" @click="chooseFromAlbum">
          <view class="album-icon-circle">
            <text class="album-icon-text">🖼️</text>
          </view>
          <text class="action-label">从相册选择</text>
        </view>
      </view>
    </view>

    <!-- 预览已拍照片 -->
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
const cameraLaunched = ref(false)

const modeLabel = computed(() => {
  const labels: Record<string, string> = {
    front: '正面照',
    side: '侧面照',
    nose: '鼻纹照'
  }
  return labels[mode.value] || '拍照'
})

const takePhoto = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['camera'],
    success: (res) => {
      capturedImage.value = res.tempFilePaths[0]
    },
    fail: (err: any) => {
      if (err?.errMsg && !err.errMsg.includes('cancel')) {
        uni.showToast({ title: '拍照失败，请检查相机权限', icon: 'none' })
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
  takePhoto()
}

const confirmPhoto = () => {
  uni.$emit('cameraCapture', {
    mode: mode.value,
    imagePath: capturedImage.value
  })
  setTimeout(() => { uni.navigateBack() }, 100)
}

const goBack = () => { uni.navigateBack() }

onLoad((options) => {
  if (options?.mode) {
    mode.value = options.mode as 'front' | 'side' | 'nose'
  }
  // 页面加载后立即调起相机
  setTimeout(() => {
    if (!cameraLaunched.value) {
      cameraLaunched.value = true
      takePhoto()
    }
  }, 300)
})
</script>

<style scoped>
.camera-page {
  min-height: 100vh;
  background: #1a1a2e;
  display: flex;
  flex-direction: column;
}

/* 顶部栏 */
.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 60rpx 30rpx 20rpx;
}

.top-back {
  width: 72rpx;
  height: 72rpx;
  background: rgba(255, 255, 255, 0.12);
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
  font-size: 34rpx;
  font-weight: 600;
  color: #ffffff;
}

.top-placeholder {
  width: 72rpx;
}

/* 引导区域 */
.guide-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20rpx 40rpx 0;
}

.guide-illustration {
  width: 500rpx;
  height: 380rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 40rpx;
}

/* 提示文字 */
.guide-tips {
  width: 100%;
  padding: 0 20rpx;
}

.guide-main {
  display: block;
  text-align: center;
  font-size: 36rpx;
  font-weight: 700;
  color: #ffffff;
  margin-bottom: 30rpx;
}

.tip-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 20rpx;
  padding: 28rpx 32rpx;
}

.tip-item {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.75);
  line-height: 1.55;
}

/* 预览区域 */
.preview-area {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.preview-image {
  flex: 1;
  width: 100%;
  background: #000000;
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

/* 底部操作按钮 */
.bottom-actions {
  display: flex;
  gap: 60rpx;
  justify-content: center;
  padding: 40rpx 60rpx 60rpx;
}

.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16rpx;
}

.camera-icon-circle {
  width: 120rpx;
  height: 120rpx;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 30rpx rgba(59, 130, 246, 0.45);
}

.camera-icon-text {
  font-size: 48rpx;
}

.album-icon-circle {
  width: 120rpx;
  height: 120rpx;
  background: rgba(255, 255, 255, 0.12);
  border: 2rpx solid rgba(255, 255, 255, 0.25);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.album-icon-text {
  font-size: 48rpx;
}

.action-label {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.8);
  font-weight: 500;
}

/* ===== 正面照引导 ===== */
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
  border: 4rpx dashed rgba(255, 255, 255, 0.55);
  border-radius: 50% 50% 45% 45%;
}

.front-ear-left {
  position: absolute;
  width: 100rpx;
  height: 140rpx;
  left: 60rpx;
  top: 20rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 50% 50% 30% 30%;
  transform: rotate(-20deg);
}

.front-ear-right {
  position: absolute;
  width: 100rpx;
  height: 140rpx;
  right: 60rpx;
  top: 20rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 50% 50% 30% 30%;
  transform: rotate(20deg);
}

.front-eye-left {
  position: absolute;
  width: 50rpx;
  height: 40rpx;
  left: 150rpx;
  top: 220rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.3);
  border-radius: 50%;
}

.front-eye-right {
  position: absolute;
  width: 50rpx;
  height: 40rpx;
  right: 150rpx;
  top: 220rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.3);
  border-radius: 50%;
}

.front-nose {
  position: absolute;
  width: 60rpx;
  height: 50rpx;
  left: 50%;
  top: 320rpx;
  transform: translateX(-50%);
  border: 4rpx dashed rgba(16, 185, 129, 0.7);
  border-radius: 40% 40% 50% 50%;
}

/* ===== 侧面照引导（优化版） ===== */
.dog-side-outline {
  width: 100%;
  height: 100%;
  position: relative;
}

/* 身体主体 - 椭圆形躯干 */
.side-body {
  position: absolute;
  width: 280rpx;
  height: 180rpx;
  left: 50%;
  top: 42%;
  transform: translate(-50%, -50%);
  border: 4rpx dashed rgba(255, 255, 255, 0.5);
  border-radius: 45% 42% 42% 45%;
}

/* 头部 - 略小于身体的圆 */
.side-head {
  position: absolute;
  width: 140rpx;
  height: 135rpx;
  left: 38rpx;
  top: 42rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.6);
  border-radius: 52% 48% 42% 50%;
}

/* 嘴巴 - 三角形延伸 */
.side-mouth {
  position: absolute;
  width: 70rpx;
  height: 50rpx;
  left: 12rpx;
  top: 120rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 50% 10% 40% 50%;
}

/* 耳朵 - 竖起的三角 */
.side-ear {
  position: absolute;
  width: 60rpx;
  height: 90rpx;
  left: 100rpx;
  top: 0rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.4);
  border-radius: 50% 50% 20% 30%;
  transform: rotate(10deg);
}

/* 颈部连接线 */
.side-neck {
  position: absolute;
  width: 80rpx;
  height: 80rpx;
  left: 130rpx;
  top: 90rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.25);
  border-radius: 20% 60% 40% 20%;
}

/* 尾巴 - 上翘的弧线 */
.side-tail {
  position: absolute;
  width: 60rpx;
  height: 110rpx;
  right: 50rpx;
  top: 32rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 80% 20% 20% 50%;
  transform: rotate(-15deg);
  border-bottom: none;
}

/* 前腿 - 左前 */
.side-leg-fl {
  position: absolute;
  width: 36rpx;
  height: 130rpx;
  left: 150rpx;
  bottom: 10rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 20rpx 20rpx 10rpx 10rpx;
}

/* 前腿 - 右前 */
.side-leg-fr {
  position: absolute;
  width: 36rpx;
  height: 130rpx;
  left: 198rpx;
  bottom: 10rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.25);
  border-radius: 20rpx 20rpx 10rpx 10rpx;
}

/* 后腿 - 左后 */
.side-leg-bl {
  position: absolute;
  width: 40rpx;
  height: 120rpx;
  right: 130rpx;
  bottom: 10rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.35);
  border-radius: 20rpx 20rpx 10rpx 10rpx;
}

/* 后腿 - 右后 */
.side-leg-br {
  position: absolute;
  width: 40rpx;
  height: 120rpx;
  right: 100rpx;
  bottom: 10rpx;
  border: 3rpx dashed rgba(255, 255, 255, 0.25);
  border-radius: 20rpx 20rpx 10rpx 10rpx;
}

/* ===== 鼻纹照引导 ===== */
.nose-circle-outer {
  width: 360rpx;
  height: 360rpx;
  border: 4rpx dashed rgba(255, 255, 255, 0.45);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nose-circle-inner {
  width: 200rpx;
  height: 200rpx;
  border: 4rpx solid rgba(16, 185, 129, 0.7);
  border-radius: 50%;
  position: relative;
}

.nose-cross-h {
  position: absolute;
  width: 100%;
  height: 2rpx;
  top: 50%;
  left: 0;
  background: rgba(16, 185, 129, 0.4);
}

.nose-cross-v {
  position: absolute;
  width: 2rpx;
  height: 100%;
  left: 50%;
  top: 0;
  background: rgba(16, 185, 129, 0.4);
}
</style>
