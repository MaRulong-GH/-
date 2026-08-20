<template>
  <view class="page">
    <view class="header-card">
      <text class="header-title">为 {{ catForm.name }} 注册识别特征</text>
      <text class="header-desc">请拍摄正面照和侧面照（必填），面部特写可选</text>
    </view>

    <!-- 照片上传区域 -->
    <view class="upload-section">
      <!-- 正面照 -->
      <view class="photo-item">
        <view class="photo-header">
          <text class="photo-title">正面照 <text class="required">*</text></text>
          <text class="photo-desc">猫咪面向镜头，确保五官清晰可见</text>
        </view>
        <view class="photo-upload-area" @click="openCamera('front')">
          <view v-if="!frontImage" class="upload-placeholder">
            <view class="upload-icon">📷</view>
            <text class="upload-text">点击拍摄正面照</text>
            <text class="upload-hint">支持相机拍摄或相册选择</text>
          </view>
          <view v-else class="photo-preview">
            <image :src="frontImage" mode="aspectFill" class="preview-image" />
            <view class="quality-badge" :class="'quality-' + frontQuality.level" v-if="frontQuality.level">
              <text class="quality-text">{{ frontQuality.label }}</text>
            </view>
            <view class="preview-overlay">
              <view class="preview-action" @click.stop="openCamera('front')">
                <text class="action-icon">🔄</text>
                <text class="action-text">重新拍摄</text>
              </view>
            </view>
          </view>
        </view>
        <text class="quality-hint" v-if="frontQuality.level === 'bad'">{{ frontQuality.hint }}</text>
      </view>

      <!-- 侧面照 -->
      <view class="photo-item">
        <view class="photo-header">
          <text class="photo-title">侧面照 <text class="required">*</text></text>
          <text class="photo-desc">拍摄猫咪侧面，展示体型轮廓</text>
        </view>
        <view class="photo-upload-area" @click="openCamera('side')">
          <view v-if="!sideImage" class="upload-placeholder">
            <view class="upload-icon">📸</view>
            <text class="upload-text">点击拍摄侧面照</text>
            <text class="upload-hint">支持相机拍摄或相册选择</text>
          </view>
          <view v-else class="photo-preview">
            <image :src="sideImage" mode="aspectFill" class="preview-image" />
            <view class="quality-badge" :class="'quality-' + sideQuality.level" v-if="sideQuality.level">
              <text class="quality-text">{{ sideQuality.label }}</text>
            </view>
            <view class="preview-overlay">
              <view class="preview-action" @click.stop="openCamera('side')">
                <text class="action-icon">🔄</text>
                <text class="action-text">重新拍摄</text>
              </view>
            </view>
          </view>
        </view>
        <text class="quality-hint" v-if="sideQuality.level === 'bad'">{{ sideQuality.hint }}</text>
      </view>

      <!-- 鼻纹照（选填） -->
      <view class="photo-item">
        <view class="photo-header">
          <text class="photo-title">面部特写 <text class="optional-tag">选填</text></text>
          <text class="photo-desc">近距离拍摄面部或鼻周（与正侧面共用同一识别模型，仅分库存储）</text>
        </view>
        <view class="photo-upload-area" @click="openCamera('nose')">
          <view v-if="!noseImage" class="upload-placeholder nose-placeholder">
            <view class="upload-icon">🔍</view>
            <text class="upload-text">点击拍摄面部特写</text>
            <text class="upload-hint">近距离拍摄，非必填</text>
          </view>
          <view v-else class="photo-preview">
            <image :src="noseImage" mode="aspectFill" class="preview-image" />
            <view class="quality-badge" :class="'quality-' + noseQuality.level" v-if="noseQuality.level">
              <text class="quality-text">{{ noseQuality.label }}</text>
            </view>
            <view class="preview-overlay">
              <view class="preview-actions-row">
                <view class="preview-action" @click.stop="openCamera('nose')">
                  <text class="action-icon">🔄</text>
                  <text class="action-text">重拍</text>
                </view>
                <view class="preview-action delete-action" @click.stop="clearNoseImage">
                  <text class="action-icon">🗑️</text>
                  <text class="action-text">删除</text>
                </view>
              </view>
            </view>
          </view>
        </view>
        <text class="quality-hint" v-if="noseQuality.level === 'bad'">{{ noseQuality.hint }}</text>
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
      <text class="tips-item">• 确保光线充足，画面清晰不模糊</text>
      <text class="tips-item">• 正面照：猫咪面向镜头，五官清晰</text>
      <text class="tips-item">• 侧面照：展示体型轮廓和毛色特征</text>
      <text class="tips-item">• 面部特写：近距离拍摄面部或鼻周（可选）</text>
      <text class="tips-item">• 系统会自动检测照片清晰度</text>
    </view>

    <!-- #ifndef H5 -->
    <canvas
      id="imageQualityCanvas"
      canvas-id="imageQualityCanvas"
      class="quality-analysis-canvas"
    ></canvas>
    <!-- #endif -->
  </view>
</template>

<script setup lang="ts">
import { ref, reactive, computed, getCurrentInstance, onMounted, onUnmounted } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { registerWithMultiImage } from '../../api/cat'
import { checkImageQuality, type QualityResult } from '../../utils/imageQuality'

const qualityCanvasInstance = getCurrentInstance()?.proxy

interface CatForm {
  name: string
  breed: string
  color: string
  gender: string
  status?: string
  birthDate: string
  description: string
  latitude?: number | null
  longitude?: number | null
  address?: string
}

const catForm = reactive<CatForm>({
  name: '',
  breed: '',
  color: '',
  gender: '',
  status: 'ACTIVE',
  birthDate: '',
  description: ''
})

const submitting = ref(false)
const frontImage = ref('')
const sideImage = ref('')
const noseImage = ref('')

const frontQuality = reactive<QualityResult>({ level: '', label: '', hint: '' })
const sideQuality = reactive<QualityResult>({ level: '', label: '', hint: '' })
const noseQuality = reactive<QualityResult>({ level: '', label: '', hint: '' })

const canSubmit = computed(() => {
  const frontOk = !!frontImage.value && frontQuality.level !== 'bad'
  const sideOk = !!sideImage.value && sideQuality.level !== 'bad'
  return frontOk && sideOk
})

const openCamera = (mode: 'front' | 'side' | 'nose') => {
  uni.showActionSheet({
    itemList: ['拍摄照片', '从相册选择'],
    success: (res) => {
      if (res.tapIndex === 0) {
        // 拍摄页走 video + SVG + absolute 的 vue 页面（含稳定抓拍与非阻塞 AI）
        uni.navigateTo({
          url: `/pages/cat/camera?mode=${mode}`,
          fail: (err) => {
            console.error('[register] navigateTo camera:', err)
            uni.showToast({
              title: err?.errMsg || '无法打开拍摄页',
              icon: 'none',
              duration: 2500
            })
          }
        })
      } else if (res.tapIndex === 1) {
        chooseFromAlbum(mode)
      }
    }
  })
}

const chooseFromAlbum = (mode: 'front' | 'side' | 'nose') => {
  uni.chooseImage({
    count: 1,
    sizeType: ['original'],
    sourceType: ['album'],
    success: (res) => {
      applyImage(mode, res.tempFilePaths[0])
    }
  })
}

const applyImage = async (mode: string, imagePath: string) => {
  if (mode === 'front') {
    frontImage.value = imagePath
    Object.assign(frontQuality, await checkImageQuality(imagePath, 'imageQualityCanvas', qualityCanvasInstance))
  } else if (mode === 'side') {
    sideImage.value = imagePath
    Object.assign(sideQuality, await checkImageQuality(imagePath, 'imageQualityCanvas', qualityCanvasInstance))
  } else if (mode === 'nose') {
    noseImage.value = imagePath
    Object.assign(noseQuality, await checkImageQuality(imagePath, 'imageQualityCanvas', qualityCanvasInstance))
  }
}

const clearNoseImage = () => {
  noseImage.value = ''
  Object.assign(noseQuality, { level: '', label: '', hint: '' })
}

const handleCameraResult = (data: { mode: string; imagePath: string }) => {
  applyImage(data.mode, data.imagePath)
}

const handleSubmit = async () => {
  if (!canSubmit.value) {
    uni.showToast({ title: '请先完成正面照和侧面照的拍摄', icon: 'none' })
    return
  }

  submitting.value = true
  try {
    const images: Array<{ filePath: string; vectorType: 'FRONT' | 'SIDE' | 'NOSE' }> = [
      { filePath: frontImage.value, vectorType: 'FRONT' },
      { filePath: sideImage.value, vectorType: 'SIDE' }
    ]
    if (noseImage.value) {
      images.push({ filePath: noseImage.value, vectorType: 'NOSE' })
    }

    await registerWithMultiImage(catForm, images)

    uni.showToast({ title: '注册成功！', icon: 'success', duration: 2000 })
    setTimeout(() => {
      try {
        uni.setStorageSync('pet_list_default_kind', 'cat')
      } catch {
        // ignore
      }
      uni.switchTab({ url: '/pages/dog/list' })
    }, 2000)
  } catch (error: any) {
    console.error('注册失败', error)
    uni.showToast({ title: error?.message || '注册失败，请重试', icon: 'none', duration: 2000 })
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  uni.$on('cameraCapture', handleCameraResult)
})

onUnmounted(() => {
  uni.$off('cameraCapture', handleCameraResult)
})

onShow(() => {})

onLoad((options) => {
  if (options?.formData) {
    try {
      const data = JSON.parse(decodeURIComponent(options.formData))
      Object.assign(catForm, data)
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

.optional-tag {
  display: inline-block;
  font-size: 22rpx;
  color: #3b82f6;
  background: #eff6ff;
  padding: 2rpx 14rpx;
  border-radius: 8rpx;
  font-weight: normal;
  margin-left: 8rpx;
}

.photo-desc {
  font-size: 24rpx;
  color: #666666;
}

.photo-upload-area {
  position: relative;
  min-height: 360rpx;
  border: 4rpx dashed #d1d5db;
  border-radius: 16rpx;
  background: #f9fafb;
  overflow: hidden;
}

.nose-placeholder {
  background: #fefce8;
  border-color: #fde68a;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 360rpx;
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
  height: 360rpx;
}

.preview-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* 清晰度徽标 */
.quality-badge {
  position: absolute;
  top: 16rpx;
  right: 16rpx;
  padding: 6rpx 20rpx;
  border-radius: 20rpx;
  z-index: 5;
}

.quality-good {
  background: rgba(16, 185, 129, 0.9);
}

.quality-ok {
  background: rgba(245, 158, 11, 0.9);
}

.quality-bad {
  background: rgba(239, 68, 68, 0.9);
}

.quality-text {
  font-size: 22rpx;
  color: #ffffff;
  font-weight: 600;
}

.quality-hint {
  display: block;
  font-size: 22rpx;
  color: #ef4444;
  margin-top: 12rpx;
  padding-left: 8rpx;
}

.quality-analysis-canvas {
  position: fixed;
  left: 0;
  top: 0;
  width: 200px;
  height: 200px;
  opacity: 0;
  pointer-events: none;
  z-index: 0;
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

.preview-actions-row {
  display: flex;
  gap: 40rpx;
}

.preview-action {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx 40rpx;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 16rpx;
}

.delete-action {
  background: rgba(254, 226, 226, 0.95);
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
  margin-bottom: 60rpx;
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
