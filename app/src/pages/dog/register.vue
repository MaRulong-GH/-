<template>
  <view class="page">
    <view class="header-card">
      <text class="header-title">为 {{ dogName }} 注册识别特征</text>
      <text class="header-desc">上传清晰的照片或视频，AI将提取特征用于后续识别</text>
    </view>

    <!-- 注册方式选择 -->
    <view class="mode-section">
      <view class="mode-title">选择注册方式</view>
      <view class="mode-options">
        <view 
          class="mode-option" 
          :class="{ active: mode === 'image' }"
          @click="mode = 'image'"
        >
          <view class="mode-icon">📷</view>
          <text class="mode-name">单张照片</text>
          <text class="mode-desc">上传一张清晰照片</text>
        </view>
        <view 
          class="mode-option" 
          :class="{ active: mode === 'multi' }"
          @click="mode = 'multi'"
        >
          <view class="mode-icon">🖼️</view>
          <text class="mode-name">多张照片</text>
          <text class="mode-desc">上传多角度照片</text>
        </view>
        <view 
          class="mode-option" 
          :class="{ active: mode === 'video' }"
          @click="mode = 'video'"
        >
          <view class="mode-icon">🎬</view>
          <text class="mode-name">视频</text>
          <text class="mode-desc">上传短视频自动提取</text>
        </view>
      </view>
    </view>

    <!-- 上传区域 -->
    <view class="upload-section">
      <!-- 单图上传 -->
      <view class="upload-area" v-if="mode === 'image'" @click="chooseImage">
        <view v-if="!imageFile">
          <view class="upload-icon">+</view>
          <text class="upload-text">点击上传照片</text>
        </view>
        <image v-else :src="imageFile" mode="aspectFill" class="preview-image" />
      </view>

      <!-- 多图上传 -->
      <view class="multi-upload" v-if="mode === 'multi'">
        <view 
          class="upload-item" 
          v-for="(img, index) in multiImages" 
          :key="index"
          @click="removeImage(index)"
        >
          <image :src="img" mode="aspectFill" class="upload-thumb" />
          <view class="remove-icon">×</view>
        </view>
        <view class="upload-item add-item" @click="chooseMultiImages" v-if="multiImages.length < 10">
          <view class="upload-icon">+</view>
        </view>
      </view>

      <!-- 视频上传 -->
      <view class="upload-area" v-if="mode === 'video'" @click="chooseVideo">
        <view v-if="!videoFile">
          <view class="upload-icon">+</view>
          <text class="upload-text">点击上传视频</text>
          <text class="upload-hint">建议30秒以内</text>
        </view>
        <video 
          v-else 
          :src="videoFile" 
          class="preview-video"
          controls
          object-fit="contain"
        />
      </view>
    </view>

    <!-- 提交按钮 -->
    <button 
      class="btn-primary submit-btn" 
      @click="handleSubmit" 
      :loading="submitting"
      :disabled="!canSubmit"
    >
      {{ submitting ? '处理中...' : '开始注册' }}
    </button>

    <view class="tips">
      <text class="tips-title">📌 拍摄建议</text>
      <text class="tips-item">• 确保光线充足，画面清晰</text>
      <text class="tips-item">• 尽量拍摄宠物正面和侧面</text>
      <text class="tips-item">• 避免遮挡宠物面部特征</text>
      <text class="tips-item">• 多角度拍摄可提高识别准确率</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { registerWithImage, registerWithVideo } from '../../api/dog'

const dogId = ref(0)
const dogName = ref('')
const mode = ref<'image' | 'multi' | 'video'>('image')
const submitting = ref(false)

const imageFile = ref('')
const multiImages = ref<string[]>([])
const videoFile = ref('')

const canSubmit = computed(() => {
  if (mode.value === 'image') return !!imageFile.value
  if (mode.value === 'multi') return multiImages.value.length > 0
  if (mode.value === 'video') return !!videoFile.value
  return false
})

// 选择单张图片
const chooseImage = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      imageFile.value = res.tempFilePaths[0]
    }
  })
}

// 选择多张图片
const chooseMultiImages = () => {
  const remaining = 10 - multiImages.value.length
  uni.chooseImage({
    count: remaining,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      multiImages.value = [...multiImages.value, ...res.tempFilePaths]
    }
  })
}

// 移除图片
const removeImage = (index: number) => {
  uni.showModal({
    title: '确认删除',
    content: '确定要删除这张图片吗？',
    success: (res) => {
      if (res.confirm) {
        multiImages.value.splice(index, 1)
      }
    }
  })
}

// 选择视频
const chooseVideo = () => {
  uni.chooseVideo({
    sourceType: ['album', 'camera'],
    maxDuration: 30,
    compressed: true,
    success: (res) => {
      videoFile.value = res.tempFilePath
    }
  })
}

// 提交注册
const handleSubmit = async () => {
  if (!canSubmit.value) return

  submitting.value = true
  try {
    if (mode.value === 'image') {
      await registerWithImage(dogId.value, imageFile.value)
    } else if (mode.value === 'multi') {
      // 逐个上传多张图片
      for (const img of multiImages.value) {
        await registerWithImage(dogId.value, img)
      }
    } else if (mode.value === 'video') {
      await registerWithVideo(dogId.value, videoFile.value, 10)
    }

    uni.showToast({ title: '注册成功', icon: 'success' })
    
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (error) {
    console.error('注册失败', error)
  } finally {
    submitting.value = false
  }
}

onLoad((options) => {
  if (options?.id) {
    dogId.value = parseInt(options.id)
  }
  if (options?.name) {
    dogName.value = decodeURIComponent(options.name)
  }
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

.header-card {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 20rpx;
  padding: 40rpx;
  margin-bottom: 30rpx;
}

.header-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #ffffff;
  display: block;
  margin-bottom: 12rpx;
}

.header-desc {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.8);
}

/* 模式选择 */
.mode-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
}

.mode-title {
  font-size: 30rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 24rpx;
}

.mode-options {
  display: flex;
  gap: 16rpx;
}

.mode-option {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24rpx 16rpx;
  background: #f5f7fa;
  border-radius: 16rpx;
  border: 4rpx solid transparent;
  transition: all 0.3s;
}

.mode-option.active {
  background: #eff6ff;
  border-color: #3b82f6;
}

.mode-icon {
  font-size: 40rpx;
  margin-bottom: 12rpx;
}

.mode-name {
  font-size: 26rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 6rpx;
}

.mode-option.active .mode-name {
  color: #3b82f6;
}

.mode-desc {
  font-size: 20rpx;
  color: #999999;
  text-align: center;
}

/* 上传区域 */
.upload-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
}

.upload-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400rpx;
  border: 4rpx dashed #d1d5db;
  border-radius: 16rpx;
  background: #f9fafb;
}

.upload-icon {
  font-size: 80rpx;
  color: #9ca3af;
  margin-bottom: 16rpx;
}

.upload-text {
  font-size: 30rpx;
  color: #666666;
}

.upload-hint {
  font-size: 24rpx;
  color: #999999;
  margin-top: 8rpx;
}

.preview-image {
  width: 100%;
  height: 400rpx;
  border-radius: 12rpx;
}

.preview-video {
  width: 100%;
  height: 400rpx;
  border-radius: 12rpx;
}

/* 多图上传 */
.multi-upload {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.upload-item {
  width: calc((100% - 32rpx) / 3);
  aspect-ratio: 1;
  position: relative;
  border-radius: 12rpx;
  overflow: hidden;
}

.upload-thumb {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.remove-icon {
  position: absolute;
  top: 8rpx;
  right: 8rpx;
  width: 40rpx;
  height: 40rpx;
  background: rgba(0, 0, 0, 0.6);
  color: #ffffff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28rpx;
}

.add-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border: 4rpx dashed #d1d5db;
}

.add-item .upload-icon {
  font-size: 60rpx;
  margin-bottom: 0;
}

/* 提交按钮 */
.submit-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 34rpx;
  font-weight: 600;
  margin-bottom: 30rpx;
}

.submit-btn[disabled] {
  background: #9ca3af;
}

/* 提示 */
.tips {
  background: #fffbeb;
  border-radius: 16rpx;
  padding: 24rpx;
}

.tips-title {
  font-size: 28rpx;
  font-weight: 600;
  color: #92400e;
  display: block;
  margin-bottom: 16rpx;
}

.tips-item {
  font-size: 24rpx;
  color: #b45309;
  display: block;
  margin-bottom: 8rpx;
  line-height: 1.6;
}
</style>
