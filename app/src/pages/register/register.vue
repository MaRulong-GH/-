<template>
  <view class="page">
    <view class="register-header">
      <text class="title">创建账户</text>
      <text class="subtitle">注册后即可使用完整功能</text>
    </view>

    <view class="register-form">
      <view class="input-group">
        <text class="input-label">用户名 <text class="required">*</text></text>
        <input
          class="input-field"
          type="text"
          v-model="form.username"
          placeholder="3-20个字符"
          :maxlength="20"
        />
      </view>

      <view class="input-group">
        <text class="input-label">密码 <text class="required">*</text></text>
        <input
          class="input-field"
          type="password"
          v-model="form.password"
          placeholder="6-20个字符"
          :maxlength="20"
        />
      </view>

      <view class="input-group">
        <text class="input-label">确认密码 <text class="required">*</text></text>
        <input
          class="input-field"
          type="password"
          v-model="form.confirmPassword"
          placeholder="再次输入密码"
          :maxlength="20"
        />
      </view>

      <view class="input-group">
        <text class="input-label">邮箱</text>
        <input
          class="input-field"
          type="text"
          v-model="form.email"
          placeholder="选填，用于找回密码"
        />
      </view>

      <view class="input-group">
        <text class="input-label">手机号</text>
        <input
          class="input-field"
          type="number"
          v-model="form.phone"
          placeholder="选填，11位手机号"
          :maxlength="11"
        />
      </view>

      <button class="btn-primary register-btn" @click="handleRegister" :loading="loading">
        注 册
      </button>

      <view class="login-link" @click="goToLogin">
        已有账号？<text class="link-text">立即登录</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useUserStore } from '../../stores/user'
import { register } from '../../api/auth'

const userStore = useUserStore()
const loading = ref(false)

const form = reactive({
  username: '',
  password: '',
  confirmPassword: '',
  email: '',
  phone: ''
})

// 验证表单
const validateForm = () => {
  if (!form.username.trim()) {
    uni.showToast({ title: '请输入用户名', icon: 'none' })
    return false
  }
  if (form.username.length < 3) {
    uni.showToast({ title: '用户名至少3个字符', icon: 'none' })
    return false
  }
  if (!form.password.trim()) {
    uni.showToast({ title: '请输入密码', icon: 'none' })
    return false
  }
  if (form.password.length < 6) {
    uni.showToast({ title: '密码至少6个字符', icon: 'none' })
    return false
  }
  if (form.password !== form.confirmPassword) {
    uni.showToast({ title: '两次密码输入不一致', icon: 'none' })
    return false
  }
  if (form.email && !/^[\w-]+(\.[\w-]+)*@[\w-]+(\.[\w-]+)+$/.test(form.email)) {
    uni.showToast({ title: '邮箱格式不正确', icon: 'none' })
    return false
  }
  if (form.phone && !/^1[3-9]\d{9}$/.test(form.phone)) {
    uni.showToast({ title: '手机号格式不正确', icon: 'none' })
    return false
  }
  return true
}

// 注册
const handleRegister = async () => {
  if (!validateForm()) return

  loading.value = true
  try {
    const res = await register({
      username: form.username.trim(),
      password: form.password,
      email: form.email || undefined,
      phone: form.phone || undefined
    })

    // 注册成功后自动登录
    if (res.data.token) {
      userStore.setLoginInfo(res.data.token, res.data.userInfo || {
        userId: res.data.userId,
        username: form.username,
        role: 'USER'
      })
    }
    
    uni.showToast({ title: '注册成功', icon: 'success' })
    
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 1500)
  } catch (error: any) {
    console.error('注册失败', error)
  } finally {
    loading.value = false
  }
}

// 跳转登录
const goToLogin = () => {
  uni.navigateBack()
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 0 40rpx;
}

.register-header {
  padding: 60rpx 0 40rpx;
}

.title {
  font-size: 44rpx;
  font-weight: bold;
  color: #333333;
  display: block;
  margin-bottom: 16rpx;
}

.subtitle {
  font-size: 28rpx;
  color: #666666;
}

.register-form {
  background: #ffffff;
  border-radius: 24rpx;
  padding: 40rpx;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.05);
}

.input-group {
  margin-bottom: 32rpx;
}

.input-label {
  font-size: 28rpx;
  color: #333333;
  font-weight: 500;
  margin-bottom: 16rpx;
  display: block;
}

.required {
  color: #ef4444;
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

.register-btn {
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

.login-link {
  text-align: center;
  margin-top: 50rpx;
  font-size: 28rpx;
  color: #666666;
}

.link-text {
  color: #3b82f6;
  font-weight: 600;
}
</style>
