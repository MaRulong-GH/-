<template>
  <view class="camera-page">
    <!-- 相机预览区域 -->
    <camera
      id="dogCamera"
      class="camera-view"
      :device-position="devicePosition"
      flash="off"
      @error="handleCameraError"
    >
      <!-- 狗头轮廓引导（仅正面照模式） -->
      <view class="guide-overlay" v-if="mode === 'face'">
        <!-- 狗头轮廓 SVG -->
        <view class="dog-guide-container">
          <svg class="dog-guide" viewBox="0 0 300 300" xmlns="http://www.w3.org/2000/svg">
            <!-- 头部轮廓 -->
            <ellipse cx="150" cy="160" rx="100" ry="110" fill="none" stroke="#ffffff" stroke-width="3" stroke-dasharray="10,5" opacity="0.8"/>
            <!-- 左耳 -->
            <ellipse cx="70" cy="60" rx="35" ry="50" fill="none" stroke="#ffffff" stroke-width="3" stroke-dasharray="10,5" opacity="0.8" transform="rotate(-15, 70, 60)"/>
            <!-- 右耳 -->
            <ellipse cx="230" cy="60" rx="35" ry="50" fill="none" stroke="#ffffff" stroke-width="3" stroke-dasharray="10,5" opacity="0.8" transform="rotate(15, 230, 60)"/>
            <!-- 鼻子区域（重点提示） -->
            <ellipse cx="150" cy="210" rx="30" ry="25" fill="none" stroke="#10b981" stroke-width="4" opacity="0.9"/>
            <!-- 左眼 -->
            <circle cx="110" cy="140" r="15" fill="none" stroke="#ffffff" stroke-width="2" stroke-dasharray="5,3" opacity="0.6"/>
            <!-- 右眼 -->
            <circle cx="190" cy="140" r="15" fill="none" stroke="#ffffff" stroke-width="2" stroke-dasharray="5,3" opacity="0.6"/>
          </svg>
        </view>
        
        <!-- 引导文字 -->
        <view class="guide-text">
          <text class="guide-main">请将狗狗正面对准轮廓</text>
          <text class="guide-sub">绿色区域为鼻纹采集区域，请确保清晰</text>
        </view>
      </view>
      
      <!-- 全身照引导 -->
      <view class="guide-overlay fullbody" v-if="mode === 'body'">
        <view class="body-guide-frame"></view>
        <view class="guide-text">
          <text class="guide-main">请拍摄狗狗全身照</text>
          <text class="guide-sub">确保狗狗完整出现在画面中</text>
        </view>
      </view>
    </camera>
    
    <!-- 底部控制栏 -->
    <view class="controls">
      <!-- 返回按钮 -->
      <view class="control-btn back-btn" @click="goBack">
        <text class="btn-icon">✕</text>
      </view>
      
      <!-- 拍照按钮 -->
      <view class="capture-btn" @click="takePhoto">
        <view class="capture-btn-inner"></view>
      </view>
      
      <!-- 切换摄像头 -->
      <view class="control-btn switch-btn" @click="switchCamera">
        <text class="btn-icon">🔄</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

const mode = ref<'face' | 'body'>('face')
const cameraRef = ref<any>(null)
const devicePosition = ref<'back' | 'front'>('back')

// 拍照
const takePhoto = () => {
  const ctx = (uni.createCameraContext as any)('dogCamera')
  ctx.takePhoto({
    quality: 'high',
    success: (res: any) => {
      console.log('拍照成功:', res.tempImagePath)
      
      // 使用全局事件总线传递数据
      uni.$emit('cameraCapture', {
        mode: mode.value,
        imagePath: res.tempImagePath
      })
      
      // 延迟返回，确保事件已发送
      setTimeout(() => {
        uni.navigateBack()
      }, 100)
    },
    fail: (err: any) => {
      console.error('拍照失败:', err)
      uni.showToast({
        title: '拍照失败，请重试',
        icon: 'none'
      })
    }
  })
}

// 切换摄像头
const switchCamera = () => {
  devicePosition.value = devicePosition.value === 'back' ? 'front' : 'back'
}

// 相机错误处理
const handleCameraError = (err: any) => {
  console.error('相机错误:', err)
  uni.showModal({
    title: '相机无法使用',
    content: '请检查相机权限或尝试从相册选择照片',
    confirmText: '从相册选择',
    success: (res) => {
      if (res.confirm) {
        chooseFromAlbum()
      } else {
        uni.navigateBack()
      }
    }
  })
}

// 从相册选择
const chooseFromAlbum = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album'],
    success: (res) => {
      uni.$emit('cameraCapture', {
        mode: mode.value,
        imagePath: res.tempFilePaths[0]
      })
      uni.navigateBack()
    }
  })
}

// 返回
const goBack = () => {
  uni.navigateBack()
}

onLoad((options) => {
  if (options?.mode) {
    mode.value = options.mode as 'face' | 'body'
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

.camera-view {
  flex: 1;
  width: 100%;
  position: relative;
}

/* 引导层 */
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

.dog-guide-container {
  width: 70%;
  max-width: 500rpx;
  height: auto;
  display: flex;
  align-items: center;
  justify-content: center;
}

.dog-guide {
  width: 100%;
  height: auto;
}

.guide-text {
  position: absolute;
  bottom: 200rpx;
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
  color: #10b981;
  text-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.8);
}

/* 全身照引导 */
.fullbody .body-guide-frame {
  width: 80%;
  height: 70%;
  border: 4rpx dashed rgba(255, 255, 255, 0.6);
  border-radius: 24rpx;
}

.fullbody .guide-sub {
  color: #ffffff;
}

/* 控制栏 */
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

/* 拍照按钮 */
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
