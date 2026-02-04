<template>
  <view class="page">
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
        />
      </view>

      <view class="input-group">
        <text class="input-label">毛色</text>
        <input
          class="input-field"
          type="text"
          v-model="form.color"
          placeholder="如：金色、黑色"
        />
      </view>

      <view class="input-group">
        <text class="input-label">性别</text>
        <view class="gender-options">
          <view 
            class="gender-option" 
            :class="{ active: form.gender === 'MALE' }"
            @click="form.gender = 'MALE'"
          >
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
        <text class="input-label">出生日期</text>
        <picker mode="date" :value="form.birthDate" @change="onDateChange">
          <view class="input-field picker-field">
            <text :class="{ 'placeholder': !form.birthDate }">
              {{ form.birthDate || '请选择出生日期' }}
            </text>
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
    </view>

    <button class="btn-primary submit-btn" @click="handleSubmit" :loading="loading">
      {{ loading ? '提交中...' : '添加宠物' }}
    </button>
  </view>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { createDog } from '../../api/dog'

const loading = ref(false)

const form = reactive({
  name: '',
  breed: '',
  color: '',
  gender: 'UNKNOWN',
  birthDate: '',
  description: ''
})

// 日期选择
const onDateChange = (e: any) => {
  form.birthDate = e.detail.value
}

// 提交表单
const handleSubmit = async () => {
  if (!form.name.trim()) {
    uni.showToast({ title: '请输入宠物名称', icon: 'none' })
    return
  }

  loading.value = true
  try {
    const res = await createDog({
      name: form.name.trim(),
      breed: form.breed || undefined,
      color: form.color || undefined,
      gender: form.gender,
      birthDate: form.birthDate || undefined,
      description: form.description || undefined
    })

    uni.showToast({ title: '添加成功', icon: 'success' })
    
    // 跳转到注册识别页面
    setTimeout(() => {
      uni.redirectTo({ 
        url: `/pages/dog/register?id=${res.data.id}&name=${encodeURIComponent(form.name)}` 
      })
    }, 1500)
  } catch (error) {
    console.error('添加失败', error)
  } finally {
    loading.value = false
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

.submit-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 34rpx;
  font-weight: 600;
}
</style>
