<script setup lang="ts">
import { onLaunch, onShow, onHide } from '@dcloudio/uni-app'
import { useUserStore } from './stores/user'

onLaunch(() => {
  console.log('App Launch')
  // 初始化用户状态
  const userStore = useUserStore()
  userStore.initFromStorage()
})

onShow(() => {
  console.log('App Show')
  // 每次应用显示时，检查登录状态
  // 如果token已过期或被清除，确保状态同步
  const userStore = useUserStore()
  const token = uni.getStorageSync('token')
  if (!token && userStore.isLoggedIn) {
    // 如果存储中没有token但store中还有，说明可能被清除了，同步状态
    userStore.logout()
  }
})

onHide(() => {
  console.log('App Hide')
})
</script>

<style>
/* nvue 页面不支持 body/:root/伪类等全局选择器，避免被 nvue-css 插件编译报错 */
/* #ifndef APP-NVUE */
/* 全局样式 */
page {
  background-color: #f5f5f5;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC',
    'Hiragino Sans GB', 'Microsoft YaHei', 'Helvetica Neue', Helvetica, Arial,
    sans-serif;
}

.container {
  padding: 30rpx;
}

/* 主题色 */
:root {
  --primary-color: #3b82f6;
  --success-color: #10b981;
  --warning-color: #f59e0b;
  --danger-color: #ef4444;
  --text-color: #333333;
  --text-secondary: #666666;
  --text-placeholder: #999999;
  --border-color: #e5e5e5;
  --bg-color: #f5f5f5;
}

/* 按钮样式 */
.btn-primary {
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
  border: none;
  border-radius: 50rpx;
  font-size: 32rpx;
  font-weight: 500;
  padding: 0;
  text-align: center;
  box-shadow: 0 8rpx 24rpx rgba(59, 130, 246, 0.35);
  transition: all 0.3s ease;
}

.btn-primary::after {
  border: none;
}

.btn-primary:active {
  transform: scale(0.98);
  opacity: 0.9;
  box-shadow: 0 4rpx 12rpx rgba(59, 130, 246, 0.25);
}

/* 次要按钮 */
.btn-secondary {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #ffffff;
  color: #3b82f6;
  border: 2rpx solid #3b82f6;
  border-radius: 50rpx;
  font-size: 32rpx;
  font-weight: 500;
  padding: 0;
  text-align: center;
  transition: all 0.3s ease;
}

.btn-secondary::after {
  border: none;
}

.btn-secondary:active {
  background: #f0f7ff;
  transform: scale(0.98);
}

/* 危险按钮 */
.btn-danger {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #ffffff;
  color: #ef4444;
  border: 2rpx solid #ef4444;
  border-radius: 50rpx;
  font-size: 32rpx;
  font-weight: 500;
  padding: 0;
  text-align: center;
  transition: all 0.3s ease;
}

.btn-danger::after {
  border: none;
}

.btn-danger:active {
  background: #fef2f2;
  transform: scale(0.98);
}

/* 卡片样式 */
.card {
  background: #ffffff;
  border-radius: 16rpx;
  padding: 30rpx;
  margin-bottom: 20rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.05);
}

/* 输入框样式 */
.input-group {
  margin-bottom: 30rpx;
}

.input-label {
  font-size: 28rpx;
  color: #666666;
  margin-bottom: 12rpx;
}

.input-field {
  width: 100%;
  height: 88rpx;
  background: #f5f5f5;
  border-radius: 12rpx;
  padding: 0 24rpx;
  font-size: 30rpx;
  box-sizing: border-box;
}
/* #endif */
</style>
