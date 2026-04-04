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
        <!-- 顶部图片区域：多张轮播 / 单张直接展示 -->
        <view class="card-images">
          <swiper
            v-if="getDogImages(dog).length > 1"
            class="dog-swiper"
            :indicator-dots="true"
            :autoplay="false"
            indicator-color="rgba(255,255,255,0.4)"
            indicator-active-color="#ffffff"
            @click.stop
          >
            <swiper-item v-for="(img, idx) in getDogImages(dog)" :key="idx">
              <image
                :src="getImageUrl(img)"
                mode="aspectFill"
                class="dog-photo-full"
              />
            </swiper-item>
          </swiper>
          <image
            v-else-if="getDogImages(dog).length === 1"
            :src="getImageUrl(getDogImages(dog)[0])"
            mode="aspectFill"
            class="dog-photo-full"
          />
          <view v-else class="dog-photo-placeholder-full">🐕</view>
          <view class="photo-count-tag" v-if="getDogImages(dog).length > 1">
            {{ getDogImages(dog).length }}张注册照
          </view>
        </view>
        
        <!-- 底部信息 -->
        <view class="card-content">
          <view class="info-section">
            <view class="section-title">犬只信息</view>
            <view class="info-grid">
              <view class="info-item">
                <text class="info-label">犬只ID</text>
                <text class="info-value">{{ dog.id }}</text>
              </view>
              <view class="info-item">
                <text class="info-label">犬只名称</text>
                <text class="info-value primary">{{ dog.name }}</text>
              </view>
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
                <text class="info-value">{{ genderText(dog.gender) }}</text>
              </view>
              <view class="info-item">
                <text class="info-label">状态</text>
                <text class="info-value status" :class="'status-' + (dog.status || 'ACTIVE')">
                  {{ statusText(dog.status) }}
                </text>
              </view>
            </view>
          </view>
        </view>
        
        <!-- 右下角箭头 -->
        <view class="card-arrow">›</view>
      </view>
    </view>

    <!-- 空状态 -->
    <view class="empty-state" v-else-if="!loading">
      <view class="empty-icon">🐶</view>
      <text class="empty-text">还没有添加宠物</text>
      <button class="btn-primary empty-btn" @click="goToAdd">添加我的宠物</button>
    </view>

    <!-- 加载中 -->
    <view class="loading-state" v-if="loading && !dogs.length">
      <text class="loading-text">加载中...</text>
    </view>

    <!-- 分页：加载更多 / 没有更多 -->
    <view class="pagination-footer" v-if="dogs.length > 0">
      <view v-if="loadingMore" class="load-more">
        <text class="load-more-text">加载中...</text>
      </view>
      <view v-else-if="hasMore" class="load-more load-more-btn" @click="loadMore">
        <text class="load-more-text">加载更多</text>
      </view>
      <view v-else-if="total > 0" class="load-more no-more">
        <text class="load-more-text">共 {{ total }} 只，没有更多了</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { onShow, onReachBottom } from '@dcloudio/uni-app'
import { getMyDogs } from '../../api/dog'
import { getImageUrl } from '../../utils/request'
import { useUserStore } from '../../stores/user'

const userStore = useUserStore()

interface Dog {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  status?: string
  imagePath?: string
  imagePaths?: string[]
}

const PAGE_SIZE = 10
const dogs = ref<Dog[]>([])
const loading = ref(false)
const loadingMore = ref(false)
const page = ref(1)
const total = ref(0)
const hasMore = ref(true)

// 检查登录状态
const checkLogin = () => {
  if (!userStore.isLoggedIn) {
    uni.showModal({
      title: '提示',
      content: '请先登录后再查看宠物列表',
      confirmText: '去登录',
      cancelText: '取消',
      success: (res) => {
        if (res.confirm) {
          uni.navigateTo({ url: '/pages/login/login' })
        }
      }
    })
    return false
  }
  return true
}

// 加载宠物列表（第一页，会清空列表）
const loadDogs = async () => {
  if (!userStore.isLoggedIn) {
    dogs.value = []
    loading.value = false
    return
  }
  page.value = 1
  hasMore.value = true
  loading.value = true
  try {
    const res = await getMyDogs({ page: 1, size: PAGE_SIZE })
    const data = res.data
    if (data && typeof data === 'object' && Array.isArray(data.records)) {
      dogs.value = data.records
      total.value = data.total ?? 0
      hasMore.value = dogs.value.length < total.value
    } else {
      dogs.value = []
      total.value = 0
      hasMore.value = false
    }
  } catch (error) {
    console.error('加载失败', error)
    if (error && typeof error === 'object' && 'code' in error && (error as any).code === 401) {
      dogs.value = []
    }
  } finally {
    loading.value = false
  }
}

// 加载更多（下一页，追加到列表）
const loadMore = async () => {
  if (!userStore.isLoggedIn || !hasMore.value || loadingMore.value) return
  loadingMore.value = true
  try {
    const nextPage = page.value + 1
    const res = await getMyDogs({ page: nextPage, size: PAGE_SIZE })
    const data = res.data
    if (data && typeof data === 'object' && Array.isArray(data.records)) {
      dogs.value = dogs.value.concat(data.records)
      total.value = data.total ?? total.value
      page.value = nextPage
      hasMore.value = dogs.value.length < total.value
    } else {
      hasMore.value = false
    }
  } catch (error) {
    console.error('加载更多失败', error)
  } finally {
    loadingMore.value = false
  }
}

// 获取犬只所有注册图片（优先 imagePaths，回退 imagePath）
const getDogImages = (dog: Dog): string[] => {
  if (dog.imagePaths && dog.imagePaths.length > 0) {
    return dog.imagePaths
  }
  if (dog.imagePath) {
    return [dog.imagePath]
  }
  return []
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
    'FOUND': '已找回',
    'STRAY': '流浪'
  }
  return map[status || 'ACTIVE'] || '正常'
}

// 状态样式
const statusClass = (status?: string) => {
  return {
    'status-active': status === 'ACTIVE' || !status,
    'status-lost': status === 'LOST',
    'status-found': status === 'FOUND',
    'status-stray': status === 'STRAY'
  }
}

// 跳转添加
const goToAdd = () => {
  if (!checkLogin()) {
    return
  }
  uni.navigateTo({ url: '/pages/dog/add' })
}

// 查看详情 - 将数据传递过去，避免再次请求
const viewDetail = (dog: Dog) => {
  console.log('列表页传递的宠物数据:', dog)
  console.log('图片路径:', dog.imagePath)
  const dogData = encodeURIComponent(JSON.stringify(dog))
  uni.navigateTo({ url: `/pages/dog/detail?id=${dog.id}&dogData=${dogData}` })
}

/** 编辑宠物保存成功后刷新列表数据 */
const onDogInfoUpdated = () => {
  if (userStore.isLoggedIn) loadDogs()
}

onMounted(() => {
  uni.$on('dogInfoUpdated', onDogInfoUpdated)
  // 检查登录状态
  if (!userStore.isLoggedIn) {
    dogs.value = []
    return
  }
  loadDogs()
})

onUnmounted(() => {
  uni.$off('dogInfoUpdated', onDogInfoUpdated)
})

onShow(() => {
  if (!userStore.isLoggedIn) {
    dogs.value = []
    return
  }
  loadDogs()
})

// 上拉触底时加载更多
onReachBottom(() => {
  if (hasMore.value && !loading.value && !loadingMore.value) {
    loadMore()
  }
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
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
  font-size: 28rpx;
  font-weight: 500;
  padding: 0 36rpx;
  height: 64rpx;
  line-height: 64rpx;
  border-radius: 32rpx;
  border: none;
  box-shadow: 0 6rpx 16rpx rgba(59, 130, 246, 0.3);
  transition: all 0.3s ease;
}

.add-btn::after {
  border: none;
}

.add-btn:active {
  transform: scale(0.96);
  opacity: 0.9;
}

/* 宠物列表 */
.dog-list {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

/* 宠物卡片样式 - 竖向布局：图片在上，信息在下 */
.dog-card {
  background: #ffffff;
  border-radius: 16rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.08);
  position: relative;
}

.card-images {
  width: 100%;
  height: 400rpx;
  position: relative;
}

.dog-swiper {
  width: 100%;
  height: 400rpx;
}

.dog-photo-full {
  width: 100%;
  height: 400rpx;
  object-fit: cover;
}

.dog-photo-placeholder-full {
  width: 100%;
  height: 400rpx;
  background: linear-gradient(135deg, #fef3c7, #fbbf24);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 96rpx;
}

.photo-count-tag {
  position: absolute;
  top: 16rpx;
  right: 16rpx;
  background: rgba(0, 0, 0, 0.5);
  color: #ffffff;
  font-size: 22rpx;
  padding: 6rpx 16rpx;
  border-radius: 16rpx;
  z-index: 2;
}

.card-content {
  padding: 24rpx;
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

.info-item.full-width {
  width: 100%;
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

.card-arrow {
  position: absolute;
  right: 16rpx;
  top: 50%;
  transform: translateY(-50%);
  font-size: 40rpx;
  color: #cccccc;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 140rpx 0;
  background: #ffffff;
  border-radius: 24rpx;
  margin-top: 40rpx;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.06);
}

.empty-icon {
  font-size: 140rpx;
  margin-bottom: 30rpx;
}

.empty-text {
  font-size: 32rpx;
  color: #666666;
  margin-bottom: 50rpx;
}

.empty-btn {
  width: 360rpx;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 32rpx;
  border-radius: 48rpx;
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

/* 分页底部 */
.pagination-footer {
  margin-top: 32rpx;
  padding-bottom: 40rpx;
}

.load-more {
  text-align: center;
  padding: 24rpx 0;
}

.load-more-text {
  font-size: 26rpx;
  color: #999999;
}

.load-more-btn .load-more-text {
  color: #3b82f6;
}

.load-more-btn:active {
  opacity: 0.8;
}

.no-more .load-more-text {
  color: #cccccc;
}
</style>
