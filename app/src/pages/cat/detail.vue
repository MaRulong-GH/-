<template>
  <view class="page">
    <view class="pet-card" v-if="cat">
      <view class="card-image">
        <image
          v-if="cat.imagePath && cat.imagePath.trim()"
          :src="getImageUrl(cat.imagePath)"
          mode="aspectFill"
          class="pet-photo"
        />
        <view v-else class="pet-photo-placeholder">🐱</view>
      </view>
      <view class="card-content">
        <view class="info-section">
          <view class="section-title">猫咪信息</view>
          <view class="info-grid">
            <view class="info-item">
              <text class="info-label">猫咪ID</text>
              <text class="info-value">{{ cat.id }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">名称</text>
              <text class="info-value primary">{{ cat.name }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">品种</text>
              <text class="info-value">{{ cat.breed || '未知' }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">毛色</text>
              <text class="info-value">{{ cat.color || '未知' }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">性别</text>
              <text class="info-value">{{ genderText }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">状态</text>
              <text class="info-value status" :class="'status-' + (cat.status || 'ACTIVE')">
                {{ statusText }}
              </text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <view class="desc-card" v-if="cat && cat.description">
      <view class="section-title">描述信息</view>
      <text class="desc-content">{{ cat.description }}</text>
    </view>

    <view class="desc-card" v-if="cat && (cat.address || (cat.latitude != null && cat.longitude != null))">
      <view class="section-title">位置信息</view>
      <view class="location-content" v-if="cat.address">{{ cat.address }}</view>
      <view class="location-content" v-else>
        {{ Number(cat.latitude).toFixed(6) }}, {{ Number(cat.longitude).toFixed(6) }}
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getImageUrl } from '../../utils/request'

interface CatDetail {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  description?: string
  status?: string
  imagePath?: string
  latitude?: number
  longitude?: number
  address?: string
}

const cat = ref<CatDetail | null>(null)

const genderText = computed(() => {
  const map: Record<string, string> = {
    MALE: '公',
    FEMALE: '母',
    UNKNOWN: '未知'
  }
  return map[cat.value?.gender || 'UNKNOWN'] || '未知'
})

const statusText = computed(() => {
  const map: Record<string, string> = {
    ACTIVE: '正常',
    LOST: '走失',
    FOUND: '已找回',
    STRAY: '流浪'
  }
  return map[cat.value?.status || 'ACTIVE'] || '正常'
})

onLoad((options) => {
  if (options?.catData) {
    try {
      const raw = JSON.parse(decodeURIComponent(options.catData))
      cat.value = {
        id: raw.id,
        name: raw.name,
        breed: raw.breed,
        color: raw.color,
        gender: raw.gender,
        description: raw.description,
        status: raw.status,
        imagePath: raw.imagePath,
        latitude: raw.latitude,
        longitude: raw.longitude,
        address: raw.address
      }
    } catch (e) {
      console.error('解析猫咪数据失败', e)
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

.pet-card {
  display: flex;
  background: #ffffff;
  border-radius: 16rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.08);
  margin-bottom: 30rpx;
}

.card-image {
  width: 240rpx;
  min-height: 320rpx;
  position: relative;
  flex-shrink: 0;
}

.pet-photo {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.pet-photo-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #fce7f3, #f9a8d4);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 80rpx;
}

.card-content {
  flex: 1;
  padding: 20rpx 24rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.info-section {
  width: 100%;
}

.section-title {
  font-size: 26rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 16rpx;
  padding-left: 12rpx;
  border-left: 6rpx solid #3b82f6;
}

.info-grid {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.info-item {
  width: 100%;
  display: flex;
  align-items: baseline;
  padding: 2rpx 0;
  box-sizing: border-box;
}

.info-label {
  font-size: 22rpx;
  color: #999999;
  min-width: 90rpx;
  flex-shrink: 0;
}

.info-value {
  font-size: 24rpx;
  color: #333333;
  word-break: break-all;
}

.info-value.primary {
  color: #3b82f6;
  font-weight: 500;
}

.info-value.status {
  padding: 2rpx 12rpx;
  border-radius: 8rpx;
  font-size: 22rpx;
}

.info-value.status-ACTIVE {
  background: #d1fae5;
  color: #059669;
}

.info-value.status-LOST {
  background: #fee2e2;
  color: #dc2626;
}

.info-value.status-FOUND {
  background: #dbeafe;
  color: #2563eb;
}

.info-value.status-STRAY {
  background: #fef3c7;
  color: #b45309;
}

.desc-card {
  background: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 30rpx;
}

.desc-content {
  font-size: 28rpx;
  color: #666666;
  line-height: 1.6;
}

.location-content {
  font-size: 28rpx;
  color: #666666;
  line-height: 1.6;
  word-break: break-all;
}
</style>
