<template>
  <view class="page">
    <view class="form-card">
      <view class="input-group">
        <text class="input-label">注册手机号</text>
        <input
          class="input-field"
          type="number"
          v-model="form.phone"
          placeholder="请输入注册时的手机号"
          :maxlength="11"
        />
      </view>

      <view class="input-group">
        <text class="input-label">短信验证码</text>
        <view class="code-row">
          <input
            class="input-field code-input"
            type="number"
            v-model="form.code"
            placeholder="请输入短信验证码"
            :maxlength="6"
          />
          <button
            class="code-btn"
            :disabled="sending || countdown > 0"
            @click.stop="handleSendCode"
          >
            {{ countdown > 0 ? `${countdown}s` : '获取验证码' }}
          </button>
        </view>
      </view>

      <view class="input-group">
        <text class="input-label">新密码</text>
        <input
          class="input-field"
          type="password"
          v-model="form.newPassword"
          placeholder="请输入新的登录密码（6-20位）"
          :maxlength="20"
        />
      </view>

      <view class="input-group">
        <text class="input-label">确认新密码</text>
        <input
          class="input-field"
          type="password"
          v-model="form.confirmPassword"
          placeholder="请再次输入新密码"
          :maxlength="20"
        />
      </view>
    </view>

    <button class="btn-primary submit-btn" @click="handleReset" :loading="submitting">
      确认重置密码
    </button>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { sendResetCode, resetPassword } from '../../api/auth'

const form = reactive({
  phone: '',
  code: '',
  newPassword: '',
  confirmPassword: ''
})

const sending = ref(false)
const submitting = ref(false)
const countdown = ref(0)
let timer: ReturnType<typeof setInterval> | null = null

const phoneRegex = /^1[3-9]\d{9}$/

const startCountdown = () => {
  countdown.value = 60
  if (timer) clearInterval(timer)
  timer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0 && timer) {
      clearInterval(timer)
      timer = null
    }
  }, 1000)
}

const handleSendCode = async () => {
  if (!form.phone.trim()) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!phoneRegex.test(form.phone.trim())) {
    uni.showToast({ title: '手机号格式不正确', icon: 'none' })
    return
  }
  sending.value = true
  try {
    await sendResetCode(form.phone.trim())
    uni.showToast({ title: '验证码已发送', icon: 'success' })
    startCountdown()
  } catch (e: any) {
    console.error('发送验证码失败', e)
  } finally {
    sending.value = false
  }
}

const handleReset = async () => {
  const phone = form.phone.trim()
  if (!phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!phoneRegex.test(phone)) {
    uni.showToast({ title: '手机号格式不正确', icon: 'none' })
    return
  }
  if (!form.code.trim()) {
    uni.showToast({ title: '请输入验证码', icon: 'none' })
    return
  }
  if (!form.newPassword.trim()) {
    uni.showToast({ title: '请输入新密码', icon: 'none' })
    return
  }
  if (form.newPassword.length < 6) {
    uni.showToast({ title: '密码至少6个字符', icon: 'none' })
    return
  }
  if (form.newPassword !== form.confirmPassword) {
    uni.showToast({ title: '两次密码输入不一致', icon: 'none' })
    return
  }

  submitting.value = true
  try {
    await resetPassword({
      phone,
      code: form.code.trim(),
      newPassword: form.newPassword
    })
    uni.showToast({ title: '密码重置成功，请使用新密码登录', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (e: any) {
    console.error('重置密码失败', e)
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

.form-card {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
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

.input-field {
  width: 100%;
  height: 96rpx;
  background: #f5f7fa;
  border-radius: 16rpx;
  padding: 0 30rpx;
  font-size: 30rpx;
  box-sizing: border-box;
}

.code-row {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.code-input {
  flex: 1;
}

.code-btn {
  padding: 0 28rpx;
  height: 80rpx;
  line-height: 80rpx;
  border-radius: 40rpx;
  font-size: 26rpx;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
}

.code-btn[disabled] {
  background: #9ca3af;
}

.submit-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 34rpx;
  font-weight: 600;
}
</style>

