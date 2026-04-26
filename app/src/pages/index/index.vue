<template>
  <view class="page">
    <!-- 头部 Banner -->
    <view class="banner">
      <view class="banner-content">
        <text class="banner-title">宠物犬识别</text>
        <text class="banner-desc">AI智能识别，帮助走失宠物回家</text>
      </view>
    </view>

    <view class="main-content">
      <!-- 搜索记录轮播 -->
      <view v-if="searchRecords.length" class="carousel-section">
        <view class="section-header">
          <text class="section-title">最新识别动态</text>
          <text class="section-badge">{{ searchRecords.length }}条记录</text>
        </view>
        <swiper
          class="record-swiper"
          :autoplay="true"
          :interval="3500"
          :circular="true"
          :indicator-dots="true"
          indicator-color="rgba(59,130,246,0.2)"
          indicator-active-color="#3b82f6"
        >
          <swiper-item v-for="record in searchRecords" :key="record.id">
            <view class="record-card" @click="goToSearch">
              <view class="record-images">
                <view class="record-img-box">
                  <image
                    v-if="record.searchImagePath"
                    :src="getImageUrl(record.searchImagePath)"
                    mode="aspectFill"
                    class="record-img"
                  />
                  <view v-else class="record-img-empty">
                    <text class="empty-icon">📷</text>
                  </view>
                  <text class="img-label">搜索照片</text>
                </view>

                <view class="record-arrow-box">
                  <text class="record-arrow">→</text>
                  <text
                    class="record-similarity"
                    :class="getSimilarityClass(record.topSimilarity)"
                  >{{ formatSimilarity(record.topSimilarity) }}</text>
                </view>

                <view class="record-img-box">
                  <image
                    v-if="record.matchedDogImage"
                    :src="getImageUrl(record.matchedDogImage)"
                    mode="aspectFill"
                    class="record-img"
                  />
                  <view v-else class="record-img-empty">
                    <text class="empty-icon">🐕</text>
                  </view>
                  <text class="img-label">匹配结果</text>
                </view>
              </view>

              <view class="record-detail">
                <view v-if="record.status === 'SUCCESS'" class="record-info-row">
                  <text class="record-dog-name">{{ record.matchedDogName || '未知犬只' }}</text>
                  <text v-if="record.matchedOwnerName" class="record-owner">
                    主人：{{ record.matchedOwnerName }}
                  </text>
                </view>
                <view v-else class="record-info-row">
                  <text class="record-no-match">暂未匹配到结果</text>
                </view>
                <text class="record-time">{{ formatTime(record.createdAt) }}</text>
              </view>
            </view>
          </swiper-item>
        </swiper>
      </view>

      <!-- 快捷功能 -->
      <view class="feature-section">
        <text class="section-title">快捷功能</text>
        <view class="feature-grid">
          <view class="feature-item" @click="goToSearch">
            <view class="feature-icon search-icon">
              <text class="icon-text">🔍</text>
            </view>
            <view class="feature-text">
              <text class="feature-name">寻找主人</text>
              <text class="feature-desc">拍照识别走失宠物</text>
            </view>
          </view>

          <view class="feature-item" @click="goToRegister">
            <view class="feature-icon register-icon">
              <text class="icon-text">📝</text>
            </view>
            <view class="feature-text">
              <text class="feature-name">注册宠物</text>
              <text class="feature-desc">录入宠物特征信息</text>
            </view>
          </view>

          <view class="feature-item" @click="goToMyDogs">
            <view class="feature-icon dog-icon">
              <text class="icon-text">🐶</text>
            </view>
            <view class="feature-text">
              <text class="feature-name">我的宠物</text>
              <text class="feature-desc">管理已注册宠物</text>
            </view>
          </view>

          <view class="feature-item" @click="goToStray">
            <view class="feature-icon stray-icon">
              <text class="icon-text">🐾</text>
            </view>
            <view class="feature-text">
              <text class="feature-name">流浪宠物</text>
              <text class="feature-desc">查看附近流浪宠物</text>
            </view>
          </view>

          <view class="feature-item" @click="goToProfile">
            <view class="feature-icon user-icon">
              <text class="icon-text">👤</text>
            </view>
            <view class="feature-text">
              <text class="feature-name">个人中心</text>
              <text class="feature-desc">账户设置与管理</text>
            </view>
          </view>
        </view>
      </view>

      <!-- 数据概括（风格与快捷功能一致） -->
      <view class="summary-wrapper">
        <text class="section-title">数据概括</text>
        <view class="summary-grid">
          <view class="summary-card users">
            <view class="summary-icon">
              <text class="icon-text">👥</text>
            </view>
            <view class="summary-text">
              <text class="summary-value">{{ overview?.totalUsers ?? '--' }}</text>
              <text class="summary-label">总用户数</text>
            </view>
          </view>
          <view class="summary-card pets">
            <view class="summary-icon">
              <text class="icon-text">🐾</text>
            </view>
            <view class="summary-text summary-pets-text">
              <text class="summary-value">{{ totalPetsDisplay }}</text>
              <text class="summary-label">注册宠物</text>
              <view class="pets-split">
                <text class="pets-split-line">犬 {{ overview?.totalDogs ?? '--' }}</text>
                <text class="pets-split-line">猫 {{ overview?.totalCats ?? '--' }}</text>
              </view>
            </view>
          </view>
          <view class="summary-card search">
            <view class="summary-icon">
              <text class="icon-text">🔍</text>
            </view>
            <view class="summary-text">
              <text class="summary-value">{{ overview?.totalSearchRecords ?? '--' }}</text>
              <text class="summary-label">累计搜索次数</text>
            </view>
          </view>
          <view class="summary-card success">
            <view class="summary-icon">
              <text class="icon-text">✅</text>
            </view>
            <view class="summary-text">
              <text class="summary-value">{{ overview?.totalMatchCount ?? '--' }}</text>
              <text class="summary-label">成功匹配次数</text>
            </view>
          </view>
        </view>
      </view>

    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '../../stores/user'
import { getLatestSearchRecords, type SearchRecordItem } from '../../api/search'
import { getStatisticsOverview, type StatisticsOverview } from '../../api/statistics'
import { getImageUrl } from '../../utils/request'

const userStore = useUserStore()
const searchRecords = ref<SearchRecordItem[]>([])
const overview = ref<StatisticsOverview>()

/** 犬 + 猫；旧接口无 totalCats 时按 0 计 */
const totalPetsDisplay = computed(() => {
  const o = overview.value
  if (!o) return '--'
  const dogs = o.totalDogs
  if (dogs === undefined || dogs === null) return '--'
  const cats = o.totalCats ?? 0
  return String(Number(dogs) + Number(cats))
})

const fetchRecords = async () => {
  try {
    const res = await getLatestSearchRecords(5)
    searchRecords.value = res.data || []
  } catch {
    searchRecords.value = []
  }
}

const fetchOverview = async () => {
  try {
    const res = await getStatisticsOverview()
    overview.value = res.data
  } catch {
    overview.value = undefined
  }
}

const formatSimilarity = (sim?: number) => {
  if (sim === undefined || sim === null) return '--'
  return (sim * 100).toFixed(0) + '%'
}

const getSimilarityClass = (sim?: number) => {
  if (!sim) return 'sim-low'
  if (sim >= 0.9) return 'sim-high'
  if (sim >= 0.7) return 'sim-mid'
  return 'sim-low'
}

const formatTime = (dateStr?: string) => {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const now = new Date()
  const diffMs = now.getTime() - d.getTime()
  const diffMin = Math.floor(diffMs / 60000)
  if (diffMin < 1) return '刚刚'
  if (diffMin < 60) return `${diffMin}分钟前`
  const diffHour = Math.floor(diffMin / 60)
  if (diffHour < 24) return `${diffHour}小时前`
  const diffDay = Math.floor(diffHour / 24)
  if (diffDay < 7) return `${diffDay}天前`
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

const goToSearch = () => {
  uni.switchTab({ url: '/pages/search/search' })
}

const goToRegister = () => {
  if (!userStore.isLoggedIn) {
    uni.showToast({ title: '请先登录', icon: 'none' })
    setTimeout(() => {
      uni.navigateTo({ url: '/pages/login/login' })
    }, 1500)
    return
  }
  uni.navigateTo({ url: '/pages/dog/add' })
}

const goToMyDogs = () => {
  if (!userStore.isLoggedIn) {
    uni.showToast({ title: '请先登录', icon: 'none' })
    setTimeout(() => {
      uni.navigateTo({ url: '/pages/login/login' })
    }, 1500)
    return
  }
  uni.switchTab({ url: '/pages/dog/list' })
}

const goToStray = () => {
  uni.navigateTo({ url: '/pages/stray/list' })
}

const goToProfile = () => {
  uni.switchTab({ url: '/pages/user/profile' })
}

// tabBar 页切换回首页时不会再次触发 onMounted，需用 onShow 刷新接口数据
onShow(() => {
  fetchRecords()
  fetchOverview()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f0f2f5;
}

/* Banner */
.banner {
  background: linear-gradient(135deg, #3b82f6, #1d4ed8);
  padding: 50rpx 40rpx 70rpx;
  border-radius: 0 0 40rpx 40rpx;
}

.banner-content {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.banner-title {
  font-size: 44rpx;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 12rpx;
}

.banner-desc {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.8);
}

/* 主内容区域 */
.main-content {
  margin-top: -30rpx;
  padding: 0 24rpx 40rpx;
  position: relative;
  z-index: 1;
}

/* 数据概括（与快捷功能风格一致） */
.summary-wrapper {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 28rpx;
  box-shadow: 0 2rpx 16rpx rgba(0, 0, 0, 0.05);
}

.summary-wrapper .section-title {
  margin-bottom: 24rpx;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
}

.summary-card {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx 20rpx;
  background: #f8fafc;
  border-radius: 16rpx;
}

.summary-icon {
  width: 80rpx;
  height: 80rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 20rpx;
}

.summary-card.users .summary-icon {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
}

.summary-card.pets .summary-icon {
  background: linear-gradient(135deg, #22c55e, #16a34a);
}

.summary-pets-text {
  min-width: 0;
}

.pets-split {
  display: flex;
  flex-direction: column;
  gap: 2rpx;
  margin-top: 6rpx;
}

.pets-split-line {
  font-size: 22rpx;
  color: #6b7280;
  line-height: 1.35;
}

.summary-card.search .summary-icon {
  background: linear-gradient(135deg, #fbbf24, #f59e0b);
}

.summary-card.success .summary-icon {
  background: linear-gradient(135deg, #f97316, #ea580c);
}

.summary-text {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.summary-value {
  font-size: 32rpx;
  font-weight: 700;
  color: #1f2937;
}

.summary-label {
  font-size: 22rpx;
  color: #9ca3af;
}

/* 通用 Section */
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: 600;
  color: #1f2937;
}

.section-badge {
  font-size: 22rpx;
  color: #3b82f6;
  background: rgba(59, 130, 246, 0.1);
  padding: 4rpx 16rpx;
  border-radius: 20rpx;
}

/* 轮播区域 */
.carousel-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 28rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 16rpx rgba(0, 0, 0, 0.05);
}

.record-swiper {
  height: 300rpx;
}

.record-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  padding: 0 8rpx;
}

.record-images {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
}

.record-img-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.record-img {
  width: 160rpx;
  height: 160rpx;
  border-radius: 16rpx;
  background: #f3f4f6;
}

.record-img-empty {
  width: 160rpx;
  height: 160rpx;
  border-radius: 16rpx;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-icon {
  font-size: 48rpx;
  opacity: 0.4;
}

.img-label {
  font-size: 20rpx;
  color: #9ca3af;
}

.record-arrow-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
  margin-bottom: 24rpx;
}

.record-arrow {
  font-size: 40rpx;
  color: #d1d5db;
}

.record-similarity {
  font-size: 24rpx;
  font-weight: 700;
  padding: 2rpx 14rpx;
  border-radius: 16rpx;
}

.sim-high {
  color: #16a34a;
  background: rgba(22, 163, 74, 0.1);
}

.sim-mid {
  color: #d97706;
  background: rgba(217, 119, 6, 0.1);
}

.sim-low {
  color: #9ca3af;
  background: rgba(156, 163, 175, 0.1);
}

.record-detail {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 12rpx;
}

.record-info-row {
  display: flex;
  align-items: center;
  gap: 16rpx;
  flex: 1;
}

.record-dog-name {
  font-size: 26rpx;
  font-weight: 600;
  color: #1f2937;
}

.record-owner {
  font-size: 22rpx;
  color: #6b7280;
}

.record-no-match {
  font-size: 24rpx;
  color: #9ca3af;
}

.record-time {
  font-size: 20rpx;
  color: #9ca3af;
  flex-shrink: 0;
}

/* 快捷功能 */
.feature-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 28rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 16rpx rgba(0, 0, 0, 0.05);
}

.feature-section .section-title {
  margin-bottom: 24rpx;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 24rpx 20rpx;
  background: #f8fafc;
  border-radius: 16rpx;
  transition: all 0.2s;
}

.feature-item:active {
  transform: scale(0.97);
  background: #eff6ff;
}

.feature-icon {
  width: 80rpx;
  height: 80rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 20rpx;
  flex-shrink: 0;
}

.icon-text {
  font-size: 36rpx;
}

.search-icon {
  background: linear-gradient(135deg, #fbbf24, #f59e0b);
}

.register-icon {
  background: linear-gradient(135deg, #34d399, #10b981);
}

.dog-icon {
  background: linear-gradient(135deg, #60a5fa, #3b82f6);
}

.stray-icon {
  background: linear-gradient(135deg, #fb923c, #ea580c);
}

.user-icon {
  background: linear-gradient(135deg, #a78bfa, #8b5cf6);
}

.feature-text {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.feature-name {
  font-size: 28rpx;
  font-weight: 600;
  color: #1f2937;
}

.feature-desc {
  font-size: 22rpx;
  color: #9ca3af;
}

/* 使用指南 */
.guide-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 28rpx;
  box-shadow: 0 2rpx 16rpx rgba(0, 0, 0, 0.05);
}

.guide-section .section-title {
  margin-bottom: 24rpx;
}

.guide-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.guide-item {
  display: flex;
  align-items: center;
  gap: 20rpx;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f3f4f6;
}

.guide-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.guide-step {
  width: 48rpx;
  height: 48rpx;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.step-num {
  color: #ffffff;
  font-size: 24rpx;
  font-weight: bold;
}

.guide-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.guide-item-title {
  font-size: 28rpx;
  font-weight: 600;
  color: #1f2937;
}

.guide-item-desc {
  font-size: 24rpx;
  color: #6b7280;
  line-height: 1.5;
}
</style>
