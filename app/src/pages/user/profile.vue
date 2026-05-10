<template>
  <view class="page">
    <!-- 用户信息 -->
    <view class="user-card" v-if="userStore.isLoggedIn">
      <view class="user-avatar">
        <text class="avatar-text">{{ avatarText }}</text>
      </view>
      <view class="user-info">
        <text class="user-name">{{ displayName }}</text>
        <text class="user-role">{{ roleText }}</text>
        <text v-if="userAddress" class="user-location">📍 {{ userAddress }}</text>
      </view>
    </view>

    <!-- 未登录状态 -->
    <view class="login-card" v-else>
      <view class="login-icon">👤</view>
      <text class="login-text">登录后查看个人信息</text>
      <button class="btn-primary login-btn" @click="goToLogin">立即登录</button>
    </view>

    <!-- 功能菜单 -->
    <view class="menu-section" v-if="userStore.isLoggedIn">
      <view class="menu-item" @click="goToMyPets">
        <text class="menu-icon">🐾</text>
        <text class="menu-text">我的宠物</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goToAddDog">
        <text class="menu-icon">➕</text>
        <text class="menu-text">添加宠物</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goToSearch">
        <text class="menu-icon">🔍</text>
        <text class="menu-text">寻找主人</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item location-item" @click="changeLocation">
        <text class="menu-icon">📍</text>
        <view class="location-main">
          <text class="menu-text">修改位置</text>
          <text class="menu-location-value" v-if="userAddress">{{ userAddress }}</text>
          <text class="menu-location-value placeholder" v-else>未设置</text>
        </view>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <!-- 设置菜单 -->
    <view class="menu-section">
      <view class="menu-item" @click="showAbout">
        <text class="menu-icon">ℹ️</text>
        <text class="menu-text">关于我们</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="checkUpdate">
        <text class="menu-icon">🔄</text>
        <text class="menu-text">检查更新</text>
        <text class="menu-value">v1.0.0</text>
      </view>
    </view>

    <!-- 退出登录 -->
    <view class="logout-section" v-if="userStore.isLoggedIn">
      <button class="logout-btn" @click="handleLogout">退出登录</button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '../../stores/user'
import { getUserInfo, updateUserInfo } from '../../api/user'
import { logout as logoutApi } from '../../api/auth'

const userStore = useUserStore()
const userAddress = ref('')

/** 优先昵称，无昵称时显示 username */
const displayName = computed(() => {
  const u = userStore.userInfo
  if (!u) return ''
  const nick = u.nickname?.trim()
  return nick || u.username || ''
})

const avatarText = computed(() => {
  const name = displayName.value
  return name ? name.charAt(0).toUpperCase() : '?'
})

const roleText = computed(() => {
  if (userStore.isAdmin) return '管理员'
  return '普通用户'
})

// 获取最新用户信息
const fetchUserInfo = async () => {
  if (!userStore.isLoggedIn) return
  
  try {
    const res = await getUserInfo()
    if (res.data) {
      userStore.updateUserInfo(res.data)
      userAddress.value = res.data.address || ''
    }
  } catch (error) {
    console.error('获取用户信息失败', error)
  }
}

// 跳转登录
const goToLogin = () => {
  uni.navigateTo({ url: '/pages/login/login' })
}

// 跳转我的宠物（犬/猫统一 Tab 页）
const goToMyPets = () => {
  uni.switchTab({ url: '/pages/dog/list' })
}

// 跳转添加宠物（与注册页内「狗狗 / 猫猫」切换一致，不再弹出底部选择）
const goToAddDog = () => {
  uni.navigateTo({ url: '/pages/dog/add' })
}

// 跳转搜索
const goToSearch = () => {
  uni.switchTab({ url: '/pages/search/search' })
}

// 修改位置
const changeLocation = () => {
  uni.chooseLocation({
    useSecureNetwork: true,
    success: async (res) => {
      try {
        await updateUserInfo({
          latitude: res.latitude,
          longitude: res.longitude,
          address: res.address || res.name || ''
        })
        userAddress.value = res.address || res.name || ''
        uni.showToast({ title: '位置更新成功', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: '位置更新失败', icon: 'none' })
      }
    },
    fail: (err) => {
      if (err.errMsg && !err.errMsg.includes('cancel')) {
        uni.showToast({ title: '获取位置失败', icon: 'none' })
      }
    }
  })
}

// 关于我们
const showAbout = () => {
  uni.showModal({
    title: '宠物犬识别',
    content: '基于AI的宠物犬识别系统，帮助走失宠物找到回家的路。\n\n版本：v1.0.0',
    showCancel: false
  })
}

// 检查更新
const checkUpdate = () => {
  uni.showToast({
    title: '已是最新版本',
    icon: 'success'
  })
}

// 退出登录
const handleLogout = () => {
  uni.showModal({
    title: '确认退出',
    content: '确定要退出登录吗？',
    success: async (res) => {
      if (res.confirm) {
        try {
          await logoutApi()
        } catch (e) {
          // 忽略退出接口错误
        }
        // 清除用户状态和所有缓存
        userStore.logout()
        
        // 跳转到首页，清除所有页面数据
        uni.reLaunch({ 
          url: '/pages/index/index' 
        })
        
        uni.showToast({ title: '已退出登录', icon: 'success' })
      }
    }
  })
}

// 页面显示时刷新用户信息
onShow(() => {
  fetchUserInfo()
})

onMounted(() => {
  fetchUserInfo()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

/* 用户卡片 */
.user-card {
  display: flex;
  align-items: center;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 20rpx;
  padding: 40rpx;
  margin-bottom: 30rpx;
}

.user-avatar {
  width: 120rpx;
  height: 120rpx;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 30rpx;
}

.avatar-text {
  font-size: 48rpx;
  font-weight: bold;
  color: #ffffff;
}

.user-info {
  flex: 1;
}

.user-name {
  font-size: 36rpx;
  font-weight: bold;
  color: #ffffff;
  display: block;
  margin-bottom: 8rpx;
}

.user-role {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.8);
}

.user-location {
  font-size: 24rpx;
  color: rgba(255, 255, 255, 0.7);
  display: block;
  margin-top: 8rpx;
  line-height: 1.45;
  white-space: normal;
  word-break: break-all;
}

/* 未登录 */
.login-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  background: #ffffff;
  border-radius: 24rpx;
  padding: 80rpx 40rpx 60rpx;
  margin-bottom: 30rpx;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.06);
}

.login-icon {
  font-size: 100rpx;
  margin-bottom: 24rpx;
  opacity: 0.9;
}

.login-text {
  font-size: 32rpx;
  color: #666666;
  margin-bottom: 40rpx;
}

.login-btn {
  width: 320rpx;
  height: 88rpx;
  line-height: 88rpx;
  font-size: 32rpx;
  border-radius: 44rpx;
}

/* 菜单 */
.menu-section {
  background: #ffffff;
  border-radius: 20rpx;
  margin-bottom: 30rpx;
  overflow: hidden;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 32rpx;
  border-bottom: 2rpx solid #f5f5f5;
}

.location-item {
  align-items: flex-start;
}

.menu-item:last-child {
  border-bottom: none;
}

.menu-icon {
  font-size: 36rpx;
  margin-right: 24rpx;
}

.menu-text {
  font-size: 30rpx;
  color: #333333;
}

.menu-value {
  font-size: 26rpx;
  color: #999999;
  margin-right: 16rpx;
}

.location-main {
  flex: 1;
  min-width: 0;
  margin-right: 16rpx;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.menu-location-value {
  font-size: 26rpx;
  color: #999999;
  line-height: 1.45;
  white-space: normal;
  word-break: break-all;
}

.menu-location-value.placeholder {
  color: #bbbbbb;
}

.menu-arrow {
  margin-left: auto;
  font-size: 32rpx;
  color: #cccccc;
  flex-shrink: 0;
  text-align: right;
}

/* 退出登录 */
.logout-section {
  margin-top: 60rpx;
  padding: 0 20rpx;
}

.logout-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 96rpx;
  background: #ffffff;
  color: #ef4444;
  font-size: 32rpx;
  font-weight: 500;
  border-radius: 50rpx;
  border: 2rpx solid #fee2e2;
  box-shadow: 0 4rpx 16rpx rgba(239, 68, 68, 0.1);
  transition: all 0.3s ease;
}

.logout-btn::after {
  border: none;
}

.logout-btn:active {
  background: #fef2f2;
  transform: scale(0.98);
}
</style>
