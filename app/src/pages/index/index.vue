<template>
  <view class="page">
    <!-- 头部 Banner -->
    <view class="banner">
      <view class="banner-content">
        <text class="banner-title">🐕 宠物犬识别</text>
        <text class="banner-desc">AI智能识别，帮助走失宠物回家</text>
      </view>
    </view>

    <!-- 功能区 -->
    <view class="feature-section">
      <view class="feature-title">快捷功能</view>
      <view class="feature-grid">
        <view class="feature-item" @click="goToSearch">
          <view class="feature-icon search-icon">🔍</view>
          <text class="feature-name">寻找主人</text>
          <text class="feature-desc">拍照识别走失宠物</text>
        </view>
        
        <view class="feature-item" @click="goToRegister">
          <view class="feature-icon register-icon">📝</view>
          <text class="feature-name">注册宠物</text>
          <text class="feature-desc">录入宠物特征信息</text>
        </view>
        
        <view class="feature-item" @click="goToMyDogs">
          <view class="feature-icon dog-icon">🐶</view>
          <text class="feature-name">我的宠物</text>
          <text class="feature-desc">管理已注册宠物</text>
        </view>
        
        <view class="feature-item" @click="goToProfile">
          <view class="feature-icon user-icon">👤</view>
          <text class="feature-name">个人中心</text>
          <text class="feature-desc">账户设置与管理</text>
        </view>
      </view>
    </view>

    <!-- 使用说明 -->
    <view class="guide-section">
      <view class="guide-title">使用指南</view>
      <view class="guide-list">
        <view class="guide-item">
          <view class="guide-step">1</view>
          <view class="guide-content">
            <text class="guide-item-title">注册账号</text>
            <text class="guide-item-desc">创建个人账户，保护您的宠物信息</text>
          </view>
        </view>
        <view class="guide-item">
          <view class="guide-step">2</view>
          <view class="guide-content">
            <text class="guide-item-title">添加宠物</text>
            <text class="guide-item-desc">上传宠物照片或视频，完成特征录入</text>
          </view>
        </view>
        <view class="guide-item">
          <view class="guide-step">3</view>
          <view class="guide-content">
            <text class="guide-item-title">智能识别</text>
            <text class="guide-item-desc">发现走失宠物时，拍照即可查找主人</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { useUserStore } from '../../stores/user'

const userStore = useUserStore()

// 跳转到搜索页面
const goToSearch = () => {
  uni.switchTab({ url: '/pages/search/search' })
}

// 跳转到注册页面（需要登录）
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

// 跳转到我的宠物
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

// 跳转到个人中心
const goToProfile = () => {
  uni.switchTab({ url: '/pages/user/profile' })
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
}

/* Banner样式 */
.banner {
  background: linear-gradient(135deg, #3b82f6, #1d4ed8);
  padding: 60rpx 40rpx 80rpx;
  border-radius: 0 0 40rpx 40rpx;
}

.banner-content {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.banner-title {
  font-size: 48rpx;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 16rpx;
}

.banner-desc {
  font-size: 28rpx;
  color: rgba(255, 255, 255, 0.8);
}

/* 功能区样式 */
.feature-section {
  margin: -40rpx 30rpx 30rpx;
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.08);
}

.feature-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 30rpx;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24rpx;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 30rpx 20rpx;
  background: #f8fafc;
  border-radius: 16rpx;
  transition: all 0.3s;
}

.feature-item:active {
  transform: scale(0.98);
  background: #f1f5f9;
}

.feature-icon {
  width: 80rpx;
  height: 80rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40rpx;
  border-radius: 20rpx;
  margin-bottom: 16rpx;
}

.search-icon {
  background: linear-gradient(135deg, #f59e0b, #d97706);
}

.register-icon {
  background: linear-gradient(135deg, #10b981, #059669);
}

.dog-icon {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
}

.user-icon {
  background: linear-gradient(135deg, #8b5cf6, #7c3aed);
}

.feature-name {
  font-size: 28rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 8rpx;
}

.feature-desc {
  font-size: 22rpx;
  color: #999999;
}

/* 使用指南样式 */
.guide-section {
  margin: 0 30rpx 30rpx;
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
}

.guide-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 30rpx;
}

.guide-list {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

.guide-item {
  display: flex;
  align-items: flex-start;
  gap: 20rpx;
}

.guide-step {
  width: 48rpx;
  height: 48rpx;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
  font-size: 24rpx;
  font-weight: bold;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.guide-content {
  flex: 1;
}

.guide-item-title {
  font-size: 28rpx;
  font-weight: 600;
  color: #333333;
  display: block;
  margin-bottom: 8rpx;
}

.guide-item-desc {
  font-size: 24rpx;
  color: #666666;
  line-height: 1.5;
}
</style>
