<template>
  <view class="page">
    <view class="header-card">
      <text class="header-title">编辑宠物信息</text>
      <text class="header-desc">修改基本信息与状态（不会重新注册识别特征）</text>
    </view>

    <view class="form-card">
      <view class="input-group">
        <text class="input-label">宠物名称 <text class="required">*</text></text>
        <input
          class="input-field"
          type="text"
          v-model="form.name"
          placeholder="请输入宠物名称"
          :maxlength="50"
        />
      </view>

      <view class="input-group">
        <text class="input-label">品种</text>
        <input
          class="input-field"
          type="text"
          v-model="form.breed"
          placeholder="如：金毛、拉布拉多"
          :maxlength="100"
        />
      </view>

      <view class="input-group">
        <text class="input-label">毛色</text>
        <input
          class="input-field"
          type="text"
          v-model="form.color"
          placeholder="如：金色、黑色"
          :maxlength="100"
        />
      </view>

      <view class="input-group">
        <text class="input-label">性别</text>
        <view class="gender-options">
          <view class="gender-option" :class="{ active: form.gender === 'MALE' }" @click="form.gender = 'MALE'">
            <text class="gender-icon">♂</text>
            <text class="gender-text">公</text>
          </view>
          <view
            class="gender-option"
            :class="{ active: form.gender === 'FEMALE' }"
            @click="form.gender = 'FEMALE'"
          >
            <text class="gender-icon">♀</text>
            <text class="gender-text">母</text>
          </view>
          <view
            class="gender-option"
            :class="{ active: form.gender === 'UNKNOWN' }"
            @click="form.gender = 'UNKNOWN'"
          >
            <text class="gender-icon">?</text>
            <text class="gender-text">未知</text>
          </view>
        </view>
      </view>

      <view class="input-group">
        <text class="input-label">宠物状态</text>
        <view class="status-options">
          <view class="status-option" :class="{ active: form.status === 'ACTIVE' }" @click="form.status = 'ACTIVE'">
            <text class="status-text">在家</text>
          </view>
          <view class="status-option" :class="{ active: form.status === 'LOST' }" @click="form.status = 'LOST'">
            <text class="status-text">走失</text>
          </view>
        </view>
      </view>

      <view class="input-group">
        <text class="input-label">出生日期</text>
        <picker mode="date" :value="form.birthDate" @change="onDateChange">
          <view class="input-field picker-field">
            <text :class="{ 'placeholder': !form.birthDate }">{{ form.birthDate || '请选择出生日期' }}</text>
          </view>
        </picker>
      </view>

      <view class="input-group">
        <text class="input-label">描述</text>
        <textarea
          class="textarea-field"
          v-model="form.description"
          placeholder="描述宠物的特征、性格等"
          :maxlength="500"
        />
      </view>

      <view class="input-group">
        <text class="input-label">位置信息（可选）</text>
        <view class="location-row">
          <button class="locate-btn" @click="getCurrentLocation" :loading="locating">
            📍 自动定位
          </button>
        </view>
        <view class="location-info" v-if="form.address || (form.latitude != null && form.longitude != null)">
          <input class="input-field" type="text" v-model="form.address" placeholder="详细地址（可编辑）" />
          <text class="location-coord">经度：{{ form.longitude }} 纬度：{{ form.latitude }}</text>
        </view>
        <view class="location-placeholder" v-else>
          <text class="location-hint">未设置位置信息，可点击“自动定位”</text>
        </view>
      </view>
    </view>

    <button class="btn-primary submit-btn" @click="handleSubmit" :loading="submitting">
      保存
    </button>
  </view>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { get } from '../../utils/request'
import { updateDog } from '../../api/dog'

const dogId = ref<number>(0)

const locating = ref(false)
const submitting = ref(false)

const form = reactive({
  name: '',
  breed: '',
  color: '',
  gender: 'UNKNOWN',
  status: 'ACTIVE',
  birthDate: '',
  description: '',
  latitude: null as number | null,
  longitude: null as number | null,
  address: ''
})

const onDateChange = (e: any) => {
  form.birthDate = e.detail.value
}

const reverseGeocode = async (lat: number, lng: number) => {
  try {
    const res: any = await get('/geocode/reverse', { lat, lng }, { showLoading: false, showError: false })
    const r = res.data
    form.address = r?.address || r?.formatted_addresses?.recommend || `${lng.toFixed(4)}, ${lat.toFixed(4)}`
  } catch {
    form.address = `${lng.toFixed(4)}, ${lat.toFixed(4)}`
  }
}

const getCurrentLocation = () => {
  locating.value = true
  uni.getLocation({
    type: 'gcj02',
    success: (pos) => {
      form.latitude = pos.latitude
      form.longitude = pos.longitude
      reverseGeocode(pos.latitude, pos.longitude).finally(() => {
        locating.value = false
        uni.showToast({ title: '定位成功', icon: 'success' })
      })
    },
    fail: () => {
      locating.value = false
      uni.showToast({ title: '定位失败，请检查权限', icon: 'none' })
    }
  })
}

const handleSubmit = async () => {
  if (!form.name.trim()) {
    uni.showToast({ title: '请输入宠物名称', icon: 'none' })
    return
  }

  submitting.value = true
  try {
    await updateDog(dogId.value, {
      name: form.name.trim(),
      breed: form.breed || '',
      color: form.color || '',
      gender: form.gender,
      birthDate: form.birthDate || '',
      description: form.description || '',
      latitude: form.latitude ?? undefined,
      longitude: form.longitude ?? undefined,
      address: form.address || '',
      status: form.status
    })

    uni.showToast({ title: '保存成功', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1200)
  } catch (error) {
    console.error('保存失败', error)
    uni.showToast({ title: '保存失败', icon: 'none' })
  } finally {
    submitting.value = false
  }
}

onLoad((options) => {
  if (options?.id) dogId.value = parseInt(options.id)

  if (options?.dogData) {
    try {
      const dogData = JSON.parse(decodeURIComponent(options.dogData))
      Object.assign(form, {
        name: dogData.name || '',
        breed: dogData.breed || '',
        color: dogData.color || '',
        gender: dogData.gender || 'UNKNOWN',
        status: dogData.status || 'ACTIVE',
        birthDate: dogData.birthDate || '',
        description: dogData.description || '',
        latitude: dogData.latitude ?? null,
        longitude: dogData.longitude ?? null,
        address: dogData.address || ''
      })
    } catch (e) {
      console.error('解析 dogData 失败', e)
    }
  }
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

.header-card {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 20rpx;
  padding: 40rpx;
  margin-bottom: 30rpx;
}

.header-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #ffffff;
  display: block;
  margin-bottom: 12rpx;
}

.header-desc {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.9);
  line-height: 1.6;
  display: block;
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

.picker-field {
  display: flex;
  align-items: center;
}

.placeholder {
  color: #999999;
}

.textarea-field {
  width: 100%;
  min-height: 200rpx;
  background: #f5f7fa;
  border-radius: 16rpx;
  padding: 24rpx 30rpx;
  font-size: 30rpx;
  box-sizing: border-box;
}

/* 性别选择 */
.gender-options {
  display: flex;
  gap: 20rpx;
}

.gender-option {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24rpx;
  background: #f5f7fa;
  border-radius: 16rpx;
  border: 4rpx solid transparent;
  transition: all 0.3s;
}

.gender-option.active {
  background: #eff6ff;
  border-color: #3b82f6;
}

.gender-icon {
  font-size: 36rpx;
  margin-bottom: 8rpx;
}

.gender-option.active .gender-icon {
  color: #3b82f6;
}

.gender-text {
  font-size: 26rpx;
  color: #666666;
}

.gender-option.active .gender-text {
  color: #3b82f6;
  font-weight: 500;
}

/* 宠物状态选择 */
.status-options {
  display: flex;
  gap: 20rpx;
}

.status-option {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24rpx;
  background: #f5f7fa;
  border-radius: 16rpx;
  border: 4rpx solid transparent;
  transition: all 0.3s;
}

.status-option.active {
  background: #eff6ff;
  border-color: #3b82f6;
}

.status-text {
  font-size: 26rpx;
  color: #666666;
}

.status-option.active .status-text {
  color: #3b82f6;
  font-weight: 500;
}

.location-row {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.locate-btn {
  padding: 0 30rpx;
  height: 72rpx;
  line-height: 72rpx;
  border-radius: 36rpx;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
  font-size: 26rpx;
  border: none;
}

.location-info {
  margin-top: 16rpx;
}

.location-coord {
  display: block;
  margin-top: 10rpx;
  font-size: 24rpx;
  color: #6b7280;
}

.location-placeholder {
  margin-top: 12rpx;
}

.location-hint {
  font-size: 24rpx;
  color: #9ca3af;
}

.submit-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 34rpx;
  font-weight: 600;
  border-radius: 48rpx;
  margin-top: 10rpx;
}

.btn-primary {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
  border: none;
}

.btn-secondary {
  background: #ffffff;
  color: #374151;
  border: 2rpx solid #e5e7eb;
}
</style>

