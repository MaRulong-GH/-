<template>
  <view class="page">
    <!-- 宠物信息卡片 -->
    <view class="info-card" v-if="dog">
      <view class="info-header">
        <view class="avatar">
          <text class="avatar-emoji">🐕</text>
        </view>
        <view class="basic-info">
          <text class="dog-name">{{ dog.name }}</text>
          <view class="dog-status" :class="statusClass">
            {{ statusText }}
          </view>
        </view>
      </view>

      <view class="info-list">
        <view class="info-item">
          <text class="info-label">品种</text>
          <text class="info-value">{{ dog.breed || '未知' }}</text>
        </view>
        <view class="info-item">
          <text class="info-label">毛色</text>
          <text class="info-value">{{ dog.color || '未知' }}</text>
        </view>
        <view class="info-item">
          <text class="info-label">性别</text>
          <text class="info-value">{{ genderText }}</text>
        </view>
        <view class="info-item">
          <text class="info-label">出生日期</text>
          <text class="info-value">{{ dog.birthDate || '未知' }}</text>
        </view>
      </view>

      <view class="description" v-if="dog.description">
        <text class="desc-label">描述</text>
        <text class="desc-content">{{ dog.description }}</text>
      </view>
    </view>

    <!-- 操作按钮 -->
    <view class="actions" v-if="!isFromSearch">
      <button class="btn-primary" @click="goToRegister">
        {{ hasRegistration ? '更新识别特征' : '注册识别特征' }}
      </button>
      <button class="btn-secondary" @click="handleDelete">删除宠物</button>
    </view>

    <!-- 联系主人（搜索结果页面） -->
    <view class="contact-section" v-if="isFromSearch && dog">
      <view class="contact-title">联系主人</view>
      <view class="contact-info" v-if="dog.ownerPhone">
        <text class="contact-label">电话：</text>
        <text class="contact-value">{{ dog.ownerPhone }}</text>
        <button class="call-btn" @click="makeCall">拨打</button>
      </view>
      <view class="contact-hint" v-else>
        主人暂未公开联系方式
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getDogDetail, deleteDog } from '../../api/dog'

interface DogDetail {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
  status?: string
  ownerPhone?: string
  hasRegistration?: boolean
}

const dog = ref<DogDetail | null>(null)
const loading = ref(false)
const dogId = ref(0)
const isFromSearch = ref(false)

const genderText = computed(() => {
  const map: Record<string, string> = {
    'MALE': '公',
    'FEMALE': '母',
    'UNKNOWN': '未知'
  }
  return map[dog.value?.gender || 'UNKNOWN'] || '未知'
})

const statusText = computed(() => {
  const map: Record<string, string> = {
    'ACTIVE': '正常',
    'LOST': '走失',
    'FOUND': '已找回'
  }
  return map[dog.value?.status || 'ACTIVE'] || '正常'
})

const statusClass = computed(() => ({
  'status-active': dog.value?.status === 'ACTIVE' || !dog.value?.status,
  'status-lost': dog.value?.status === 'LOST',
  'status-found': dog.value?.status === 'FOUND'
}))

const hasRegistration = computed(() => dog.value?.hasRegistration)

// 加载详情
const loadDetail = async () => {
  if (!dogId.value) return
  
  loading.value = true
  try {
    const res = await getDogDetail(dogId.value)
    dog.value = res.data
  } catch (error) {
    console.error('加载失败', error)
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

// 跳转注册
const goToRegister = () => {
  uni.navigateTo({
    url: `/pages/dog/register?id=${dogId.value}&name=${encodeURIComponent(dog.value?.name || '')}`
  })
}

// 删除宠物
const handleDelete = () => {
  uni.showModal({
    title: '确认删除',
    content: '删除后将无法恢复，确定要删除这只宠物吗？',
    confirmColor: '#ef4444',
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteDog(dogId.value)
          uni.showToast({ title: '删除成功', icon: 'success' })
          setTimeout(() => {
            uni.navigateBack()
          }, 1500)
        } catch (error) {
          console.error('删除失败', error)
        }
      }
    }
  })
}

// 拨打电话
const makeCall = () => {
  if (dog.value?.ownerPhone) {
    uni.makePhoneCall({
      phoneNumber: dog.value.ownerPhone
    })
  }
}

onLoad((options) => {
  if (options?.id) {
    dogId.value = parseInt(options.id)
  }
  if (options?.from === 'search') {
    isFromSearch.value = true
  }
})

onMounted(() => {
  loadDetail()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

/* 信息卡片 */
.info-card {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
}

.info-header {
  display: flex;
  align-items: center;
  padding-bottom: 30rpx;
  border-bottom: 2rpx solid #f0f0f0;
  margin-bottom: 30rpx;
}

.avatar {
  width: 140rpx;
  height: 140rpx;
  background: linear-gradient(135deg, #fef3c7, #fbbf24);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 30rpx;
}

.avatar-emoji {
  font-size: 70rpx;
}

.basic-info {
  flex: 1;
}

.dog-name {
  font-size: 40rpx;
  font-weight: bold;
  color: #333333;
  display: block;
  margin-bottom: 12rpx;
}

.dog-status {
  display: inline-block;
  font-size: 24rpx;
  padding: 8rpx 20rpx;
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

.info-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24rpx;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-label {
  font-size: 24rpx;
  color: #999999;
  margin-bottom: 8rpx;
}

.info-value {
  font-size: 30rpx;
  color: #333333;
}

.description {
  margin-top: 30rpx;
  padding-top: 30rpx;
  border-top: 2rpx solid #f0f0f0;
}

.desc-label {
  font-size: 24rpx;
  color: #999999;
  display: block;
  margin-bottom: 12rpx;
}

.desc-content {
  font-size: 28rpx;
  color: #666666;
  line-height: 1.6;
}

/* 操作按钮 */
.actions {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.actions button {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 32rpx;
  border-radius: 16rpx;
}

.btn-secondary {
  background: #ffffff;
  color: #ef4444;
  border: 2rpx solid #ef4444;
}

/* 联系主人 */
.contact-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
}

.contact-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 24rpx;
}

.contact-info {
  display: flex;
  align-items: center;
}

.contact-label {
  font-size: 28rpx;
  color: #666666;
}

.contact-value {
  font-size: 30rpx;
  color: #333333;
  flex: 1;
}

.call-btn {
  background: #10b981;
  color: #ffffff;
  font-size: 26rpx;
  padding: 12rpx 32rpx;
  border-radius: 30rpx;
  border: none;
}

.contact-hint {
  font-size: 28rpx;
  color: #999999;
}
</style>
