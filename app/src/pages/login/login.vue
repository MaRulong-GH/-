<template>
  <view class="page">
    <view class="login-header">
      <view class="logo">🐕</view>
      <text class="title">宠物犬识别</text>
      <text class="subtitle">登录您的账户</text>
    </view>

    <view class="login-form">
      <view class="input-group">
        <text class="input-label">用户名 / 手机号</text>
        <input
          class="input-field"
          type="text"
          v-model="form.username"
          placeholder="请输入用户名或手机号"
          :maxlength="20"
        />
      </view>

      <view class="input-group">
        <text class="input-label">密码</text>
        <input
          class="input-field"
          type="password"
          v-model="form.password"
          placeholder="请输入密码"
          :maxlength="20"
        />
      </view>

      <button class="btn-primary login-btn" @click="handleLogin" :loading="loading">
        登 录
      </button>

      <view class="divider">
        <view class="divider-line"></view>
        <text class="divider-text">或</text>
        <view class="divider-line"></view>
      </view>

      <button class="btn-register" @click="goToRegister">
        注册新账号
      </button>

      <view class="extra-links">
        <text class="forgot-text" @click="goToResetPassword">忘记密码？</text>
      </view>

      <view class="register-link" @click="goToRegister">
        还没有账号？<text class="link-text">立即注册</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useUserStore } from '../../stores/user'
import { login } from '../../api/auth'

const userStore = useUserStore()
const loading = ref(false)

const form = reactive({
  username: '',
  password: ''
})

// 登录
const handleLogin = async () => {
  if (!form.username.trim()) {
    uni.showToast({ title: '请输入用户名', icon: 'none' })
    return
  }
  if (!form.password.trim()) {
    uni.showToast({ title: '请输入密码', icon: 'none' })
    return
  }

  loading.value = true
  try {
    const res = await login({
      username: form.username.trim(),
      password: form.password
    })

    // 保存登录信息
    userStore.setLoginInfo(res.data.token, res.data.userInfo)
    
    uni.showToast({ title: '登录成功', icon: 'success' })
    
    // 跳转到首页
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 1500)
  } catch (error: any) {
    console.error('登录失败', error)
  } finally {
    loading.value = false
  }
}

// 跳转注册
const goToRegister = () => {
  uni.navigateTo({ url: '/pages/register/register' })
}

const goToResetPassword = () => {
  uni.navigateTo({ url: '/pages/password/reset' })
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: linear-gradient(180deg, #3b82f6 0%, #1d4ed8 50%, #f5f5f5 50%);
  padding: 0 40rpx;
}

.login-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 100rpx 0 60rpx;
}

.logo {
  font-size: 100rpx;
  margin-bottom: 20rpx;
}

.title {
  font-size: 44rpx;
  font-weight: bold;
  color: #ffffff;
  margin-bottom: 16rpx;
}

.subtitle {
  font-size: 28rpx;
  color: rgba(255, 255, 255, 0.8);
}

.login-form {
  background: #ffffff;
  border-radius: 24rpx;
  padding: 50rpx 40rpx;
  box-shadow: 0 8rpx 40rpx rgba(0, 0, 0, 0.1);
}

.input-group {
  margin-bottom: 36rpx;
}

.input-label {
  font-size: 28rpx;
  color: #333333;
  font-weight: 500;
  margin-bottom: 16rpx;
  display: block;
}

.input-field {
  width: 100%;
  height: 96rpx;
  background: #f5f7fa;
  border-radius: 16rpx;
  padding: 0 30rpx;
  font-size: 30rpx;
  box-sizing: border-box;
}

.login-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100rpx;
  margin-top: 30rpx;
  font-size: 36rpx;
  font-weight: 600;
  letter-spacing: 8rpx;
  border-radius: 50rpx;
}

.divider {
  display: flex;
  align-items: center;
  margin: 50rpx 0;
}

.divider-line {
  flex: 1;
  height: 2rpx;
  background: #e8e8e8;
}

.divider-text {
  padding: 0 30rpx;
  font-size: 26rpx;
  color: #999999;
}

.btn-register {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100rpx;
  font-size: 34rpx;
  font-weight: 600;
  background: #ffffff;
  color: #3b82f6;
  border: 2rpx solid #3b82f6;
  border-radius: 50rpx;
  transition: all 0.3s ease;
}

.btn-register::after {
  border: none;
}

.btn-register:active {
  background: #f0f7ff;
  transform: scale(0.98);
}

.register-link {
  text-align: center;
  margin-top: 50rpx;
  font-size: 28rpx;
  color: #666666;
}

.link-text {
  color: #3b82f6;
  font-weight: 600;
}

.extra-links {
  margin-top: 24rpx;
  text-align: right;
}

.forgot-text {
  font-size: 26rpx;
  color: #3b82f6;
}
</style>
