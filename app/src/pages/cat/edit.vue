<template>
  <view class="page" @click="onPageClick">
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
        <view class="breed-selector">
          <input
            class="input-field"
            type="text"
            v-model="breedKeyword"
            placeholder="搜索或选择品种"
            @input="onBreedInput"
            @focus="showBreedDropdown = true"
            @click.stop
          />
          <view v-if="form.breed && !showBreedDropdown" class="breed-selected-tag" @click.stop="clearBreed">
            <text class="breed-tag-text">{{ form.breed }}</text>
            <text class="breed-tag-clear">✕</text>
          </view>
        </view>
        <view v-if="showBreedDropdown && breedOptions.length > 0" class="breed-dropdown" @click.stop>
          <scroll-view scroll-y class="breed-scroll">
            <view
              v-for="item in breedOptions"
              :key="item.id"
              class="breed-option"
              :class="{ active: form.breed === item.name }"
              @click.stop="selectBreed(item)"
            >
              <text class="breed-option-name">{{ item.name }}</text>
              <text class="breed-option-alias" v-if="item.alias">{{ item.alias }}</text>
            </view>
          </scroll-view>
        </view>
        <view v-if="showBreedDropdown && breedKeyword && breedOptions.length === 0 && !breedLoading" class="breed-dropdown">
          <view class="breed-empty">
            <text class="breed-empty-text">未找到匹配品种</text>
          </view>
        </view>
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
import { reactive, ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { get } from '../../utils/request'
import { getUniLocation, onGetLocationFail } from '../../utils/locationPermission'
import { getCatDetail, updateCat } from '../../api/cat'
import { searchCatBreeds, type CatBreed } from '../../api/catBreed'

const catId = ref<number>(0)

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

const breedKeyword = ref('')
const breedOptions = ref<CatBreed[]>([])
const showBreedDropdown = ref(false)
const breedLoading = ref(false)
let breedTimer: ReturnType<typeof setTimeout> | null = null

const fetchBreeds = async (keyword: string) => {
  breedLoading.value = true
  try {
    const res = await searchCatBreeds(keyword)
    breedOptions.value = res.data || []
  } catch {
    breedOptions.value = []
  } finally {
    breedLoading.value = false
  }
}

const onBreedInput = () => {
  if (breedTimer) clearTimeout(breedTimer)
  showBreedDropdown.value = true
  breedTimer = setTimeout(() => {
    fetchBreeds(breedKeyword.value.trim())
  }, 300)
}

/** 与添加宠物一致：选中品种后，若品种带描述则写入描述字段 */
const selectBreed = (item: CatBreed) => {
  form.breed = item.name
  breedKeyword.value = item.name
  showBreedDropdown.value = false
  if (item.description) {
    form.description = item.description
  }
}

const clearBreed = () => {
  form.breed = ''
  breedKeyword.value = ''
  breedOptions.value = []
}

const onPageClick = () => {
  if (showBreedDropdown.value) {
    showBreedDropdown.value = false
  }
}

onMounted(() => {
  fetchBreeds('')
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
  getUniLocation()
    .then((pos) => {
      form.latitude = pos.latitude
      form.longitude = pos.longitude
      return reverseGeocode(pos.latitude, pos.longitude).finally(() => {
        locating.value = false
        uni.showToast({ title: '定位成功', icon: 'success' })
      })
    })
    .catch((err: { errMsg?: string }) => {
      locating.value = false
      onGetLocationFail(err)
    })
}

const handleSubmit = async () => {
  if (!form.name.trim()) {
    uni.showToast({ title: '请输入宠物名称', icon: 'none' })
    return
  }

  submitting.value = true
  try {
    await updateCat(catId.value, {
      name: form.name.trim(),
      breed: (breedKeyword.value.trim() || form.breed || '').trim(),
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
    uni.$emit('catInfoUpdated', { catId: catId.value })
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

const applyCatPayload = (payload: Record<string, any>) => {
  Object.assign(form, {
    name: payload.name || '',
    breed: payload.breed || '',
    color: payload.color || '',
    gender: payload.gender || 'UNKNOWN',
    status: payload.status || 'ACTIVE',
    birthDate: payload.birthDate || '',
    description: payload.description || '',
    latitude: payload.latitude ?? null,
    longitude: payload.longitude ?? null,
    address: payload.address || ''
  })
  breedKeyword.value = form.breed || ''
}

onLoad(async (options) => {
  if (options?.id) catId.value = parseInt(options.id, 10)

  if (options?.catData) {
    try {
      const raw = JSON.parse(decodeURIComponent(options.catData))
      applyCatPayload(raw)
    } catch (e) {
      console.error('解析 catData 失败', e)
    }
  } else if (catId.value) {
    try {
      const res: any = await getCatDetail(catId.value)
      const d = res?.data ?? res
      if (d && typeof d === 'object') applyCatPayload(d)
    } catch (e) {
      console.error('加载猫咪详情失败', e)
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

/* 品种选择器（调用 /cat-breeds/search） */
.breed-selector {
  position: relative;
}

.breed-selected-tag {
  position: absolute;
  right: 16rpx;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  background: #eff6ff;
  border: 2rpx solid #bfdbfe;
  border-radius: 24rpx;
  padding: 6rpx 20rpx;
  gap: 8rpx;
}

.breed-tag-text {
  font-size: 24rpx;
  color: #3b82f6;
}

.breed-tag-clear {
  font-size: 22rpx;
  color: #93c5fd;
}

.breed-dropdown {
  margin-top: 8rpx;
  background: #ffffff;
  border: 2rpx solid #e5e7eb;
  border-radius: 16rpx;
  box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.08);
  overflow: hidden;
  z-index: 100;
}

.breed-scroll {
  max-height: 400rpx;
}

.breed-option {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 24rpx 30rpx;
  border-bottom: 1rpx solid #f3f4f6;
}

.breed-option:last-child {
  border-bottom: none;
}

.breed-option.active {
  background: #eff6ff;
}

.breed-option-name {
  font-size: 28rpx;
  color: #333333;
  font-weight: 500;
}

.breed-option-alias {
  font-size: 24rpx;
  color: #9ca3af;
}

.breed-empty {
  padding: 32rpx;
  text-align: center;
}

.breed-empty-text {
  font-size: 26rpx;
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

