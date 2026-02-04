<template>
  <view class="page">
    <!-- 头部 -->
    <view class="header">
      <text class="header-title">我的宠物</text>
      <button class="add-btn" @click="goToAdd">+ 添加</button>
    </view>

    <!-- 宠物列表 -->
    <view class="dog-list" v-if="dogs.length > 0">
      <view 
        class="dog-card" 
        v-for="dog in dogs" 
        :key="dog.id"
        @click="viewDetail(dog)"
      >
        <view class="dog-avatar">
          <text class="avatar-emoji">🐕</text>
        </view>
        <view class="dog-info">
          <text class="dog-name">{{ dog.name }}</text>
          <text class="dog-breed">{{ dog.breed || '未知品种' }} · {{ genderText(dog.gender) }}</text>
          <view class="dog-status" :class="statusClass(dog.status)">
            {{ statusText(dog.status) }}
          </view>
        </view>
        <view class="dog-arrow">›</view>
      </view>
    </view>

    <!-- 空状态 -->
    <view class="empty-state" v-else-if="!loading">
      <view class="empty-icon">🐶</view>
      <text class="empty-text">还没有添加宠物</text>
      <button class="btn-primary empty-btn" @click="goToAdd">添加我的宠物</button>
    </view>

    <!-- 加载中 -->
    <view class="loading-state" v-if="loading">
      <text class="loading-text">加载中...</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { getMyDogs } from '../../api/dog'

interface Dog {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  status?: string
}

const dogs = ref<Dog[]>([])
const loading = ref(false)

// 加载宠物列表
const loadDogs = async () => {
  loading.value = true
  try {
    const res = await getMyDogs()
    dogs.value = res.data || []
  } catch (error) {
    console.error('加载失败', error)
  } finally {
    loading.value = false
  }
}

// 性别文本
const genderText = (gender?: string) => {
  const map: Record<string, string> = {
    'MALE': '公',
    'FEMALE': '母',
    'UNKNOWN': '未知'
  }
  return map[gender || 'UNKNOWN'] || '未知'
}

// 状态文本
const statusText = (status?: string) => {
  const map: Record<string, string> = {
    'ACTIVE': '正常',
    'LOST': '走失',
    'FOUND': '已找回'
  }
  return map[status || 'ACTIVE'] || '正常'
}

// 状态样式
const statusClass = (status?: string) => {
  return {
    'status-active': status === 'ACTIVE' || !status,
    'status-lost': status === 'LOST',
    'status-found': status === 'FOUND'
  }
}

// 跳转添加
const goToAdd = () => {
  uni.navigateTo({ url: '/pages/dog/add' })
}

// 查看详情
const viewDetail = (dog: Dog) => {
  uni.navigateTo({ url: `/pages/dog/detail?id=${dog.id}` })
}

onMounted(() => {
  loadDogs()
})

onShow(() => {
  loadDogs()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

/* 头部 */
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30rpx;
}

.header-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #333333;
}

.add-btn {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
  font-size: 28rpx;
  padding: 16rpx 32rpx;
  border-radius: 30rpx;
  border: none;
}

/* 宠物列表 */
.dog-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.dog-card {
  display: flex;
  align-items: center;
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.05);
}

.dog-avatar {
  width: 120rpx;
  height: 120rpx;
  background: linear-gradient(135deg, #fef3c7, #fbbf24);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 24rpx;
}

.avatar-emoji {
  font-size: 60rpx;
}

.dog-info {
  flex: 1;
}

.dog-name {
  font-size: 34rpx;
  font-weight: 600;
  color: #333333;
  display: block;
  margin-bottom: 8rpx;
}

.dog-breed {
  font-size: 26rpx;
  color: #666666;
  display: block;
  margin-bottom: 12rpx;
}

.dog-status {
  display: inline-block;
  font-size: 22rpx;
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
}

.status-active {
  background: #d1fae5;
  color: #059669;
}

.status-lost {
  background: #fee2e2;
  color: #dc2626;
}

.status-found {
  background: #dbeafe;
  color: #2563eb;
}

.dog-arrow {
  font-size: 40rpx;
  color: #cccccc;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 120rpx 0;
}

.empty-icon {
  font-size: 120rpx;
  margin-bottom: 30rpx;
}

.empty-text {
  font-size: 30rpx;
  color: #666666;
  margin-bottom: 40rpx;
}

.empty-btn {
  width: 400rpx;
  height: 88rpx;
  line-height: 88rpx;
  font-size: 30rpx;
}

/* 加载中 */
.loading-state {
  display: flex;
  justify-content: center;
  padding: 60rpx 0;
}

.loading-text {
  font-size: 28rpx;
  color: #999999;
}
</style>
