<template>
  <view class="page">
    <view class="header-card">
      <text class="header-title">为 {{ dogForm.name }} 注册识别特征</text>
      <text class="header-desc">请拍摄两张照片：正面照（用于鼻纹识别）和全身照</text>
    </view>

    <!-- 照片上传区域 -->
    <view class="upload-section">
      <!-- 正面照 -->
      <view class="photo-item">
        <view class="photo-header">
          <text class="photo-title">正面照 <text class="required">*</text></text>
          <text class="photo-desc">用于鼻纹识别，请确保面部清晰</text>
        </view>
        <view class="photo-upload-area" @click="openCamera('face')">
          <view v-if="!faceImage" class="upload-placeholder">
            <view class="upload-icon">📷</view>
            <text class="upload-text">点击拍摄正面照</text>
            <text class="upload-hint">支持相机拍摄或相册选择</text>
          </view>
          <view v-else class="photo-preview">
            <image :src="faceImage" mode="aspectFill" class="preview-image" />
            <view class="preview-overlay">
              <view class="preview-action" @click.stop="openCamera('face')">
                <text class="action-icon">🔄</text>
                <text class="action-text">重新拍摄</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- 全身照 -->
      <view class="photo-item">
        <view class="photo-header">
          <text class="photo-title">全身照 <text class="required">*</text></text>
          <text class="photo-desc">用于特征识别，请确保狗狗完整入镜</text>
        </view>
        <view class="photo-upload-area" @click="openCamera('body')">
          <view v-if="!bodyImage" class="upload-placeholder">
            <view class="upload-icon">📸</view>
            <text class="upload-text">点击拍摄全身照</text>
            <text class="upload-hint">支持相机拍摄或相册选择</text>
          </view>
          <view v-else class="photo-preview">
            <image :src="bodyImage" mode="aspectFill" class="preview-image" />
            <view class="preview-overlay">
              <view class="preview-action" @click.stop="openCamera('body')">
                <text class="action-icon">🔄</text>
                <text class="action-text">重新拍摄</text>
              </view>
            </view>
          </view>
        </view>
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
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { registerWithMultiImage } from '../../api/dog'

interface DogForm {
  name: string
  breed: string
  color: string
  gender: string
  birthDate: string
  description: string
}

const dogForm = reactive<DogForm>({
  name: '',
  breed: '',
  color: '',
  gender: '',
  birthDate: '',
  description: ''
})

const submitting = ref(false)
const faceImage = ref('') // 正面照
const bodyImage = ref('') // 全身照

const canSubmit = computed(() => {
  return !!faceImage.value && !!bodyImage.value
})

// 打开相机或选择图片
const openCamera = (mode: 'face' | 'body') => {
  uni.showActionSheet({
    itemList: ['拍摄照片', '从相册选择'],
    success: (res) => {
      if (res.tapIndex === 0) {
        // 拍摄照片 - 跳转到相机页面
        uni.navigateTo({
          url: `/pages/dog/camera?mode=${mode}`
        })
      } else if (res.tapIndex === 1) {
        // 从相册选择
        chooseFromAlbum(mode)
      }
    }
  })
}

// 从相册选择
const chooseFromAlbum = (mode: 'face' | 'body') => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album'],
    success: (res) => {
      if (mode === 'face') {
        faceImage.value = res.tempFilePaths[0]
      } else {
        bodyImage.value = res.tempFilePaths[0]
      }
    }
  })
}

// 监听相机拍照结果
const handleCameraResult = (data: { mode: string; imagePath: string }) => {
  if (data.mode === 'face') {
    faceImage.value = data.imagePath
  } else if (data.mode === 'body') {
    bodyImage.value = data.imagePath
  }
}

// 提交注册
const handleSubmit = async () => {
  if (!canSubmit.value) {
    uni.showToast({ 
      title: '请完成两张照片的拍摄', 
      icon: 'none' 
    })
    return
  }

  submitting.value = true
  try {
    // 构建图片数组，包含 vectorType
    const images: Array<{ filePath: string; vectorType: 'NOSE' | 'BODY' }> = [
      { filePath: faceImage.value, vectorType: 'NOSE' },   // 正面照 -> 鼻纹
      { filePath: bodyImage.value, vectorType: 'BODY' }    // 全身照 -> 全身
    ]
    
    // 循环调用单图注册接口
    await registerWithMultiImage(dogForm, images)

    // 显示成功提示
    uni.showToast({ 
      title: '注册成功！', 
      icon: 'success',
      duration: 2000
    })
    
    setTimeout(() => {
      // 跳转到宠物列表
      uni.switchTab({ url: '/pages/dog/list' })
    }, 2000)
  } catch (error: any) {
    console.error('注册失败', error)
    // 显示错误提示
    uni.showToast({ 
      title: error?.message || '注册失败，请重试', 
      icon: 'none',
      duration: 2000
    })
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  // 监听相机拍照事件（使用全局事件总线）
  uni.$on('cameraCapture', handleCameraResult)
})

onUnmounted(() => {
  // 移除事件监听
  uni.$off('cameraCapture', handleCameraResult)
})

// 页面显示时也监听（处理从相机页面返回的情况）
onShow(() => {
  // 检查是否有待处理的相机结果（通过全局事件）
  // 这个会在相机页面返回时触发
})

onLoad((options) => {
  if (options?.formData) {
    try {
      const data = JSON.parse(decodeURIComponent(options.formData))
      Object.assign(dogForm, data)
    } catch (e) {
      console.error('解析表单数据失败', e)
    }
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

/* 上传区域 */
.upload-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
}

.photo-item {
  margin-bottom: 40rpx;
}

.photo-item:last-child {
  margin-bottom: 0;
}

.photo-header {
  margin-bottom: 20rpx;
}

.photo-title {
  font-size: 30rpx;
  font-weight: 600;
  color: #333333;
  display: block;
  margin-bottom: 8rpx;
}

.required {
  color: #ef4444;
  font-size: 24rpx;
}

.photo-desc {
  font-size: 24rpx;
  color: #666666;
}

.photo-upload-area {
  position: relative;
  min-height: 400rpx;
  border: 4rpx dashed #d1d5db;
  border-radius: 16rpx;
  background: #f9fafb;
  overflow: hidden;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400rpx;
  padding: 40rpx;
}

.upload-icon {
  font-size: 80rpx;
  margin-bottom: 16rpx;
}

.upload-text {
  font-size: 30rpx;
  color: #666666;
  margin-bottom: 8rpx;
}

.upload-hint {
  font-size: 24rpx;
  color: #999999;
}

.photo-preview {
  position: relative;
  width: 100%;
  height: 400rpx;
}

.preview-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
}

.photo-preview:active .preview-overlay {
  opacity: 1;
}

.preview-action {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx 40rpx;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 16rpx;
}

.action-icon {
  font-size: 40rpx;
  margin-bottom: 8rpx;
}

.action-text {
  font-size: 26rpx;
  color: #333333;
}

/* 提交按钮 */
.submit-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100rpx;
  font-size: 34rpx;
  font-weight: 600;
  margin-bottom: 30rpx;
  border-radius: 50rpx;
}

.submit-btn[disabled] {
  background: linear-gradient(135deg, #9ca3af, #6b7280);
  box-shadow: none;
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
