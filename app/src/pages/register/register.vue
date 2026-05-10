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
          placeholder="3-20个字符，仅英文/数字/下划线"
          :maxlength="20"
          @input="onUsernameInput"
        />
        <text v-if="form.username && !isUsernameValid" class="field-hint error">仅支持英文字母、数字和下划线</text>
      </view>

      <view class="input-group">
        <text class="input-label">昵称</text>
        <input
          class="input-field"
          type="text"
          v-model="form.nickname"
          placeholder="选填，用于展示的名称"
          :maxlength="50"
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
        <text class="input-label">手机号 <text class="required">*</text></text>
        <input
          class="input-field"
          type="number"
          v-model="form.phone"
          placeholder="11位手机号"
          :maxlength="11"
        />
      </view>

      <!-- 位置信息 -->
      <view class="input-group">
        <text class="input-label">位置信息</text>

        <!-- 操作按钮 -->
        <view class="location-actions">
          <button
            class="action-btn"
            type="primary"
            size="mini"
            :loading="locating"
            @click="autoLocate"
          >📍 自动定位</button>
          <button
            class="action-btn"
            type="default"
            size="mini"
            @click="openMapPicker"
          >🗺️ 地图选点</button>
        </view>

        <!-- 位置详情卡片 -->
        <view v-if="form.latitude != null && form.longitude != null" class="location-card">
          <view class="loc-info-row">
            <text class="loc-label">详细地址</text>
            <text class="loc-value">{{ form.address || '未知地址' }}</text>
          </view>
          <view v-if="locationDetail.province" class="loc-info-row">
            <text class="loc-label">省份</text>
            <text class="loc-value">{{ locationDetail.province }}</text>
          </view>
          <view v-if="locationDetail.city" class="loc-info-row">
            <text class="loc-label">城市</text>
            <text class="loc-value">{{ locationDetail.city }}</text>
          </view>
          <view v-if="locationDetail.district" class="loc-info-row">
            <text class="loc-label">区/县</text>
            <text class="loc-value">{{ locationDetail.district }}</text>
          </view>
          <view class="loc-info-row">
            <text class="loc-label">经度</text>
            <text class="loc-value coords">{{ form.longitude.toFixed(6) }}</text>
          </view>
          <view class="loc-info-row">
            <text class="loc-label">纬度</text>
            <text class="loc-value coords">{{ form.latitude.toFixed(6) }}</text>
          </view>
          <view class="loc-clear-row" @click="clearLocation">
            <text class="clear-text">清除位置</text>
          </view>
        </view>

        <!-- 未定位提示 -->
        <view v-else class="location-empty">
          <text class="empty-text">暂未获取位置，请点击上方按钮定位或选点</text>
        </view>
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
import { get } from '../../utils/request'
import { getUniLocation, onGetLocationFail } from '../../utils/locationPermission'

const userStore = useUserStore()
const loading = ref(false)
const locating = ref(false)

const form = reactive({
  username: '',
  nickname: '',
  password: '',
  confirmPassword: '',
  email: '',
  phone: '',
  latitude: null as number | null,
  longitude: null as number | null,
  address: ''
})

const usernameRegex = /^[a-zA-Z0-9_]*$/
const isUsernameValid = ref(true)

const onUsernameInput = () => {
  const filtered = form.username.replace(/[^a-zA-Z0-9_]/g, '')
  if (filtered !== form.username) {
    form.username = filtered
  }
  isUsernameValid.value = usernameRegex.test(form.username)
}

const locationDetail = reactive({
  province: '',
  city: '',
  district: ''
})

function applyLocation(lat: number, lng: number, address: string, detail?: {province?: string; city?: string; district?: string}) {
  form.latitude = lat
  form.longitude = lng
  form.address = address || ''
  locationDetail.province = detail?.province || ''
  locationDetail.city = detail?.city || ''
  locationDetail.district = detail?.district || ''
}

// ========== 自动定位 ==========
const autoLocate = () => {
  locating.value = true
  getUniLocation()
    .then((pos) => reverseGeocode(pos.latitude, pos.longitude))
    .catch((err: { errMsg?: string }) => {
      if (typeof navigator !== 'undefined' && navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
          (pos) => {
            reverseGeocode(pos.coords.latitude, pos.coords.longitude)
          },
          () => {
            locating.value = false
            onGetLocationFail(err)
          },
          { enableHighAccuracy: true, timeout: 15000 }
        )
      } else {
        locating.value = false
        onGetLocationFail(err)
      }
    })
}

// 逆地理编码：经纬度 → 详细地址（通过后端代理 /api/v1/geocode/reverse）
async function reverseGeocode(lat: number, lng: number) {
  try {
    const res: any = await get('/geocode/reverse', { lat, lng }, { showLoading: false })
    locating.value = false

    if (res.data) {
      const r = res.data
      const addr = r.address || r.formatted_addresses?.recommend || ''
      const detail = {
        province: r.address_component?.province || '',
        city: r.address_component?.city || '',
        district: r.address_component?.district || ''
      }
      applyLocation(lat, lng, addr, detail)
      uni.showToast({ title: '定位成功', icon: 'success' })
    } else {
      applyLocation(lat, lng, '')
      uni.showToast({ title: '定位成功，地址解析失败', icon: 'none' })
    }
  } catch (e) {
    locating.value = false
    applyLocation(lat, lng, '')
    uni.showToast({ title: '定位成功，地址解析失败', icon: 'none' })
  }
}

// ========== 地图选点 ==========
const openMapPicker = () => {
  uni.chooseLocation({
    useSecureNetwork: true,
    success: (res: any) => {
      const raw = res.data || res
      let lat = raw.latitude ?? raw.lat
      let lng = raw.longitude ?? raw.lng
      if (lat != null && lng != null) {
        lat = typeof lat === 'string' ? parseFloat(lat) : lat
        lng = typeof lng === 'string' ? parseFloat(lng) : lng
        const name = (raw.name || '').trim()
        const addr = (raw.address || '').trim()
        const fullAddr = name && addr ? `${name}（${addr}）` : (addr || name || '')
        // 拿到经纬度后，再调逆地理编码获取省市区详情
        reverseGeocode(lat, lng)
        if (fullAddr) {
          form.address = fullAddr
        }
      }
    },
    fail: (err: any) => {
      if (err && err.errMsg && !err.errMsg.includes('cancel')) {
        uni.showToast({ title: '选点失败', icon: 'none' })
      }
    }
  })
}

const clearLocation = () => {
  form.latitude = null
  form.longitude = null
  form.address = ''
  locationDetail.province = ''
  locationDetail.city = ''
  locationDetail.district = ''
}

// ========== 表单验证与注册 ==========
const validateForm = () => {
  if (!form.username.trim()) {
    uni.showToast({ title: '请输入用户名', icon: 'none' })
    return false
  }
  if (form.username.length < 3) {
    uni.showToast({ title: '用户名至少3个字符', icon: 'none' })
    return false
  }
  if (!usernameRegex.test(form.username)) {
    uni.showToast({ title: '用户名只能包含英文、数字和下划线', icon: 'none' })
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
  if (!form.phone.trim()) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return false
  }
  if (!/^1[3-9]\d{9}$/.test(form.phone)) {
    uni.showToast({ title: '手机号格式不正确', icon: 'none' })
    return false
  }
  return true
}

const handleRegister = async () => {
  if (!validateForm()) return

  loading.value = true
  try {
    const res = await register({
      username: form.username.trim(),
      nickname: form.nickname.trim() || undefined,
      password: form.password,
      email: form.email || undefined,
      phone: form.phone.trim(),
      latitude: form.latitude || undefined,
      longitude: form.longitude || undefined,
      address: form.address || undefined
    })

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

const goToLogin = () => {
  uni.navigateBack()
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 0 40rpx;
  padding-bottom: 60rpx;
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

.field-hint {
  font-size: 22rpx;
  margin-top: 8rpx;
  display: block;
}

.field-hint.error {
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

/* 操作按钮行 */
.location-actions {
  display: flex;
  gap: 20rpx;
  margin-bottom: 20rpx;
}

.action-btn {
  flex: 1;
}

/* 位置详情卡片 */
.location-card {
  background: #f8fafc;
  border: 2rpx solid #e8ecf0;
  border-radius: 16rpx;
  padding: 24rpx;
}

.loc-info-row {
  display: flex;
  align-items: flex-start;
  padding: 12rpx 0;
  border-bottom: 1rpx solid #f0f2f5;
}

.loc-info-row:last-of-type {
  border-bottom: none;
}

.loc-label {
  font-size: 24rpx;
  color: #909399;
  width: 120rpx;
  flex-shrink: 0;
}

.loc-value {
  font-size: 26rpx;
  color: #333333;
  flex: 1;
  word-break: break-all;
}

.loc-value.coords {
  color: #409eff;
  font-family: monospace;
}

.loc-clear-row {
  text-align: right;
  padding-top: 16rpx;
  margin-top: 8rpx;
}

.clear-text {
  font-size: 24rpx;
  color: #f56c6c;
}

/* 未定位提示 */
.location-empty {
  padding: 32rpx 20rpx;
  text-align: center;
}

.empty-text {
  font-size: 24rpx;
  color: #c0c4cc;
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
