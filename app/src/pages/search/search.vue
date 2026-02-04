<template>
  <view class="page">
    <!-- 说明区域 -->
    <view class="intro-card">
      <view class="intro-icon">📷</view>
      <text class="intro-title">拍照寻找主人</text>
      <text class="intro-desc">上传或拍摄走失宠物的照片，系统将自动识别并匹配已注册的宠物信息</text>
    </view>

    <!-- 上传区域 -->
    <view class="upload-section">
      <view class="upload-area" @click="chooseImage" v-if="!selectedImage">
        <view class="upload-icon">+</view>
        <text class="upload-text">点击上传照片</text>
        <text class="upload-hint">支持JPG、PNG格式</text>
      </view>

      <view class="preview-area" v-else>
        <image class="preview-image" :src="selectedImage" mode="aspectFill" />
        <view class="preview-actions">
          <button class="btn-secondary" @click="chooseImage">重新选择</button>
          <button class="btn-primary" @click="startSearch" :loading="searching">
            {{ searching ? '识别中...' : '开始识别' }}
          </button>
        </view>
      </view>
    </view>

    <!-- 搜索结果 -->
    <view class="result-section" v-if="searchResults.length > 0">
      <view class="result-title">识别结果</view>
      <view class="result-list">
        <view 
          class="result-item" 
          v-for="item in searchResults" 
          :key="item.dogId"
          @click="viewDetail(item)"
        >
          <view class="result-avatar">🐕</view>
          <view class="result-info">
            <text class="result-name">{{ item.dogName || '未命名' }}</text>
            <text class="result-breed">{{ item.breed || '未知品种' }}</text>
          </view>
          <view class="result-similarity">
            <text class="similarity-value">{{ (item.similarity * 100).toFixed(1) }}%</text>
            <text class="similarity-label">匹配度</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 无结果提示 -->
    <view class="no-result" v-if="searched && searchResults.length === 0">
      <view class="no-result-icon">😔</view>
      <text class="no-result-text">未找到匹配的宠物</text>
      <text class="no-result-hint">请尝试上传更清晰的照片</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { searchByImage } from '../../api/search'

interface SearchResult {
  dogId: number
  dogName: string
  breed?: string
  similarity: number
  registrationId: number
  ownerName?: string
  ownerPhone?: string
}

const selectedImage = ref('')
const searching = ref(false)
const searched = ref(false)
const searchResults = ref<SearchResult[]>([])

// 选择图片
const chooseImage = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      selectedImage.value = res.tempFilePaths[0]
      searched.value = false
      searchResults.value = []
    }
  })
}

// 开始搜索
const startSearch = async () => {
  if (!selectedImage.value) {
    uni.showToast({ title: '请先选择图片', icon: 'none' })
    return
  }

  searching.value = true
  searched.value = false

  try {
    const res = await searchByImage(selectedImage.value, 10)
    searchResults.value = res.data.results || []
    searched.value = true
    
    if (searchResults.value.length > 0) {
      uni.showToast({ title: `找到${searchResults.value.length}个匹配`, icon: 'success' })
    }
  } catch (error) {
    console.error('搜索失败', error)
    searched.value = true
  } finally {
    searching.value = false
  }
}

// 查看详情
const viewDetail = (item: SearchResult) => {
  uni.navigateTo({
    url: `/pages/dog/detail?id=${item.dogId}&from=search`
  })
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

/* 介绍卡片 */
.intro-card {
  background: linear-gradient(135deg, #f59e0b, #d97706);
  border-radius: 20rpx;
  padding: 40rpx;
  text-align: center;
  margin-bottom: 30rpx;
}

.intro-icon {
  font-size: 60rpx;
  margin-bottom: 16rpx;
}

.intro-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #ffffff;
  display: block;
  margin-bottom: 12rpx;
}

.intro-desc {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.9);
  line-height: 1.6;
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
  height: 400rpx;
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
  margin-bottom: 8rpx;
}

.upload-hint {
  font-size: 24rpx;
  color: #999999;
}

/* 预览区域 */
.preview-area {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.preview-image {
  width: 100%;
  height: 400rpx;
  border-radius: 16rpx;
  margin-bottom: 30rpx;
}

.preview-actions {
  display: flex;
  gap: 20rpx;
  width: 100%;
}

.preview-actions button {
  flex: 1;
  height: 88rpx;
  line-height: 88rpx;
  font-size: 30rpx;
  border-radius: 16rpx;
}

.btn-secondary {
  background: #f3f4f6;
  color: #666666;
}

/* 搜索结果 */
.result-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
}

.result-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 24rpx;
}

.result-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.result-item {
  display: flex;
  align-items: center;
  padding: 24rpx;
  background: #f8fafc;
  border-radius: 16rpx;
}

.result-avatar {
  width: 100rpx;
  height: 100rpx;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 50rpx;
  margin-right: 24rpx;
}

.result-info {
  flex: 1;
}

.result-name {
  font-size: 32rpx;
  font-weight: 600;
  color: #333333;
  display: block;
  margin-bottom: 8rpx;
}

.result-breed {
  font-size: 26rpx;
  color: #666666;
}

.result-similarity {
  text-align: center;
}

.similarity-value {
  font-size: 36rpx;
  font-weight: bold;
  color: #10b981;
  display: block;
}

.similarity-label {
  font-size: 22rpx;
  color: #999999;
}

/* 无结果 */
.no-result {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 80rpx 0;
}

.no-result-icon {
  font-size: 100rpx;
  margin-bottom: 24rpx;
}

.no-result-text {
  font-size: 32rpx;
  color: #666666;
  margin-bottom: 12rpx;
}

.no-result-hint {
  font-size: 26rpx;
  color: #999999;
}
</style>
