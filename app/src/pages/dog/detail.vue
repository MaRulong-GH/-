<template>
  <view class="page">
    <!-- 宠物信息卡片 -->
    <view class="dog-card" v-if="dog">
      <!-- 左侧图片 -->
      <view class="card-image">
        <swiper
          v-if="registrationPhotoRelPaths.length > 1"
          class="photo-swiper"
          :indicator-dots="true"
          :autoplay="false"
          indicator-color="rgba(0,0,0,0.25)"
          indicator-active-color="#3b82f6"
        >
          <swiper-item v-for="(rel, idx) in registrationPhotoRelPaths" :key="idx">
            <image
              :src="getImageUrl(rel)"
              mode="aspectFill"
              class="dog-photo photo-preview"
              @error="handleImageError"
              @load="handleImageLoad"
              @click.stop="onPreviewRegistrationPhoto(idx)"
            />
          </swiper-item>
        </swiper>
        <image
          v-else-if="registrationPhotoRelPaths.length === 1"
          :src="getImageUrl(registrationPhotoRelPaths[0])"
          mode="aspectFill"
          class="dog-photo photo-preview"
          @error="handleImageError"
          @load="handleImageLoad"
          @click.stop="onPreviewRegistrationPhoto(0)"
        />
        <view v-else class="dog-photo-placeholder">🐕</view>
        <view v-if="registrationPhotoRelPaths.length > 1" class="photo-count-tag">
          {{ registrationPhotoRelPaths.length }}张注册照
        </view>
      </view>
      
      <!-- 右侧信息 -->
      <view class="card-content">
        <!-- 犬只信息 -->
        <view class="info-section">
          <view class="section-title">犬只信息</view>
          <view class="info-grid">
            <view class="info-item">
              <text class="info-label">犬只ID</text>
              <text class="info-value">{{ dog.id }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">犬只名称</text>
              <text class="info-value primary">{{ dog.name }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">品种</text>
              <text class="info-value">{{ dog.breed || '未知' }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">毛色</text>
              <text class="info-value">{{ dog.color || '未知' }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">性别</text>
              <text class="info-value">{{ genderText }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">状态</text>
              <text class="info-value status" :class="'status-' + (dog.status || 'ACTIVE')">
                {{ statusText }}
              </text>
            </view>
          </view>
        </view>
      </view>
    </view>
    
    <!-- 描述信息 -->
    <view class="desc-card" v-if="dog && dog.description">
      <view class="section-title">描述信息</view>
      <text class="desc-content">{{ dog.description }}</text>
    </view>

    <!-- 位置信息 -->
    <view class="desc-card" v-if="dog && (dog.address || (dog.latitude != null && dog.longitude != null))">
      <view class="section-title">位置信息</view>
      <view class="location-content" v-if="dog.address">
        {{ dog.address }}
      </view>
      <view class="location-content" v-else>
        {{ Number(dog.latitude).toFixed(6) }}, {{ Number(dog.longitude).toFixed(6) }}
      </view>
    </view>

    <!-- 操作按钮（仅自己的宠物可操作，搜索/流浪来源不显示） -->
    <view class="actions" v-if="!isFromSearch && !isFromStray">
      <button class="btn-primary" @click="goToRegister">
        {{ hasRegistration ? '更新识别特征' : '注册识别特征' }}
      </button>
      <button class="btn-secondary" @click="goToEdit">编辑信息</button>
      <button class="btn-secondary" @click="handleDelete">删除宠物</button>
    </view>

    <!-- 联系主人（搜索结果页面） -->
    <view class="contact-section" v-if="isFromSearch && dog">
      <view class="contact-title">联系主人</view>
      <view class="contact-list" v-if="dog.ownerPhone || dog.ownerEmail || dog.ownerName">
        <view class="contact-item" v-if="dog.ownerName">
          <text class="contact-label">姓名：</text>
          <text class="contact-value">{{ dog.ownerName }}</text>
        </view>
        <view class="contact-item" v-if="dog.ownerPhone">
          <text class="contact-label">电话：</text>
          <text class="contact-value">{{ dog.ownerPhone }}</text>
          <button class="call-btn" @click="makeCall">拨打</button>
        </view>
        <view class="contact-item" v-if="dog.ownerEmail">
          <text class="contact-label">邮箱：</text>
          <text class="contact-value">{{ dog.ownerEmail }}</text>
        </view>
      </view>
      <view class="contact-hint" v-else>
        主人暂未公开联系方式
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getDogDetail, deleteDog } from '../../api/dog'
import { getImageUrl, get } from '../../utils/request'
import {
  collectRegistrationPhotoPaths,
  previewRegistrationPhotos
} from '../../utils/petDetailPhotos'

interface DogDetail {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  birthDate?: string
  description?: string
  status?: string
  ownerPhone?: string
  ownerName?: string
  ownerEmail?: string
  hasRegistration?: boolean
  imagePath?: string
  imagePaths?: string[]
  latitude?: number
  longitude?: number
  address?: string
}

const dog = ref<DogDetail | null>(null)
const loading = ref(false)
const dogId = ref(0)
const isFromSearch = ref(false)
const isFromStray = ref(false)

const genderText = computed(() => {
  const map: Record<string, string> = {
    'MALE': '公',
    'FEMALE': '母',
    'UNKNOWN': '未知'
  }
  return map[dog.value?.gender || 'UNKNOWN'] || '未知'
})

const statusText = computed(() => {
  const map: Record<string, string> = {
    'ACTIVE': '正常',
    'LOST': '走失',
    'FOUND': '已找回',
    'STRAY': '流浪'
  }
  return map[dog.value?.status || 'ACTIVE'] || '正常'
})

const statusClass = computed(() => ({
  'status-active': dog.value?.status === 'ACTIVE' || !dog.value?.status,
  'status-lost': dog.value?.status === 'LOST',
  'status-found': dog.value?.status === 'FOUND',
  'status-stray': dog.value?.status === 'STRAY'
}))

/** 注册照相对路径（用于 getImageUrl），支持多张 */
const registrationPhotoRelPaths = computed(() =>
  collectRegistrationPhotoPaths(dog.value?.imagePaths, dog.value?.imagePath)
)

const hasRegistration = computed(() => registrationPhotoRelPaths.value.length > 0)

const onPreviewRegistrationPhoto = (index: number) => {
  previewRegistrationPhotos(registrationPhotoRelPaths.value, index, getImageUrl)
}

// 如果只有经纬度没有地址，尝试反查成可读地址
const fillAddressByLatLng = async () => {
  if (!dog.value) return
  if (dog.value.address && dog.value.address.trim()) return
  if (dog.value.latitude == null || dog.value.longitude == null) return
  try {
    const res: any = await get(
      '/geocode/reverse',
      { lat: dog.value.latitude, lng: dog.value.longitude },
      { showLoading: false, showError: false }
    )
    const addr = res?.data?.address || res?.data?.formatted_addresses?.recommend || ''
    if (addr && dog.value) {
      dog.value.address = addr
    }
  } catch {
    // 地址解析失败时保留经纬度显示
  }
}

// 图片加载成功
const handleImageLoad = () => {
  console.log('图片加载成功:', dog.value?.imagePath)
}

// 图片加载错误（多图时不在此清空数据，避免误伤其它张）
const handleImageError = (e: any) => {
  console.error('图片加载失败:', e)
}

// 加载详情（从我的宠物进入时）
const loadDetail = async () => {
  if (!dogId.value || isFromSearch.value) return
  
  loading.value = true
  try {
    const res = await getDogDetail(dogId.value)
    console.log('详情数据:', res.data)
    dog.value = res.data
    await fillAddressByLatLng()
  } catch (error) {
    console.error('加载失败', error)
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

// 跳转注册 - 现在需要传递完整表单数据
const goToRegister = () => {
  if (!dog.value) return
  const formData = encodeURIComponent(JSON.stringify({
    name: dog.value.name,
    breed: dog.value.breed || '',
    color: dog.value.color || '',
    gender: dog.value.gender || 'UNKNOWN',
    birthDate: dog.value.birthDate || '',
    description: dog.value.description || '',
    status: dog.value.status || 'ACTIVE'
  }))
  uni.navigateTo({
    url: `/pages/dog/register?formData=${formData}`
  })
}

// 编辑宠物信息
const goToEdit = () => {
  if (!dog.value) return
  const dogData = encodeURIComponent(JSON.stringify({
    id: dog.value.id,
    name: dog.value.name,
    breed: dog.value.breed,
    color: dog.value.color,
    gender: dog.value.gender,
    birthDate: dog.value.birthDate,
    description: dog.value.description,
    status: dog.value.status,
    latitude: (dog.value as any).latitude,
    longitude: (dog.value as any).longitude,
    address: (dog.value as any).address,
  }))
  uni.navigateTo({
    url: `/pages/dog/edit?id=${dog.value.id}&dogData=${dogData}`
  })
}

// 删除宠物
const handleDelete = () => {
  uni.showModal({
    title: '确认删除',
    content: '删除后将无法恢复，确定要删除这只宠物吗？',
    confirmColor: '#ef4444',
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteDog(dogId.value)
          uni.showToast({ title: '删除成功', icon: 'success' })
          setTimeout(() => {
            uni.navigateBack()
          }, 1500)
        } catch (error) {
          console.error('删除失败', error)
        }
      }
    }
  })
}

// 拨打电话
const makeCall = () => {
  if (dog.value?.ownerPhone) {
    uni.makePhoneCall({
      phoneNumber: dog.value.ownerPhone
    })
  }
}

onLoad((options) => {
  if (options?.id) {
    dogId.value = parseInt(options.id)
  }
  
  if (options?.from === 'stray') {
    isFromStray.value = true
  }

  if (options?.from === 'search') {
    isFromSearch.value = true
    // 从搜索结果进入，解析搜索数据
    if (options?.searchData) {
      try {
        const searchData = JSON.parse(decodeURIComponent(options.searchData))
        console.log('从搜索结果传递的数据:', searchData)
        // 将搜索结果映射到详情数据
        const pathsFromSearch =
          (Array.isArray(searchData.dogImagePaths) && searchData.dogImagePaths) ||
          (Array.isArray(searchData.imagePaths) && searchData.imagePaths) ||
          undefined
        const single =
          (typeof searchData.dogImagePath === 'string' && searchData.dogImagePath) ||
          (typeof searchData.imagePath === 'string' && searchData.imagePath) ||
          ''
        dog.value = {
          id: searchData.dogId,
          name: searchData.dogName,
          breed: searchData.breed,
          color: searchData.color,
          status: searchData.status,
          ownerPhone: searchData.ownerPhone,
          ownerName: searchData.ownerName,
          ownerEmail: searchData.ownerEmail,
          imagePaths: pathsFromSearch,
          imagePath: single || (Array.isArray(pathsFromSearch) ? pathsFromSearch[0] : '')
        }
        console.log('详情页数据（搜索来源）:', dog.value)
        console.log('图片路径:', dog.value.imagePath)
        console.log('完整图片URL:', dog.value.imagePath ? getImageUrl(dog.value.imagePath) : '无图片')
      } catch (e) {
        console.error('解析搜索数据失败', e)
      }
    }
  } else if (options?.dogData) {
    // 从我的宠物列表进入，解析传递的数据
    try {
      const dogData = JSON.parse(decodeURIComponent(options.dogData))
      console.log('从列表页传递的数据:', dogData)
      dog.value = {
        id: dogData.id,
        name: dogData.name,
        breed: dogData.breed,
        color: dogData.color,
        gender: dogData.gender,
        status: dogData.status,
        birthDate: dogData.birthDate,
        description: dogData.description,
        imagePaths: dogData.imagePaths,
        imagePath: dogData.imagePath,
        latitude: dogData.latitude,
        longitude: dogData.longitude,
        address: dogData.address
      }
      fillAddressByLatLng()
      console.log('详情页数据:', dog.value)
      console.log('图片路径:', dog.value.imagePath)
      console.log('完整图片URL:', dog.value.imagePath ? getImageUrl(dog.value.imagePath) : '无图片')
    } catch (e) {
      console.error('解析宠物数据失败', e)
      // 解析失败时尝试从API加载
      loadDetail()
    }
  }
})

/** 编辑宠物保存成功后，编辑页会 emit，此处重新拉取详情 */
const onDogInfoUpdated = (payload: { dogId?: number }) => {
  if (!dogId.value || isFromSearch.value) return
  if (payload?.dogId === dogId.value) {
    loadDetail()
  }
}

onMounted(() => {
  uni.$on('dogInfoUpdated', onDogInfoUpdated)
  // 如果没有数据，尝试从API加载
  if (!dog.value && !isFromSearch.value) {
    loadDetail()
  }
})

onUnmounted(() => {
  uni.$off('dogInfoUpdated', onDogInfoUpdated)
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

/* 宠物卡片样式 */
.dog-card {
  display: flex;
  background: #ffffff;
  border-radius: 16rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.08);
  margin-bottom: 30rpx;
}

.card-image {
  width: 240rpx;
  min-height: 320rpx;
  height: 320rpx;
  position: relative;
  flex-shrink: 0;
}

.photo-swiper {
  width: 100%;
  height: 100%;
}

.photo-count-tag {
  position: absolute;
  top: 8rpx;
  right: 8rpx;
  background: rgba(0, 0, 0, 0.55);
  color: #ffffff;
  font-size: 20rpx;
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
  z-index: 2;
}

.dog-photo {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* 提示可点击预览放大（H5 等） */
.photo-preview {
  cursor: pointer;
}

.dog-photo-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #fef3c7, #fbbf24);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 80rpx;
}

.card-content {
  flex: 1;
  padding: 20rpx 24rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.info-section {
  width: 100%;
}

.section-title {
  font-size: 26rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 16rpx;
  padding-left: 12rpx;
  border-left: 6rpx solid #3b82f6;
}

.info-grid {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.info-item {
  width: 100%;
  display: flex;
  align-items: baseline;
  padding: 2rpx 0;
  box-sizing: border-box;
}

.info-item.full-width {
  width: 100%;
}

.info-label {
  font-size: 22rpx;
  color: #999999;
  min-width: 90rpx;
  flex-shrink: 0;
}

.info-value {
  font-size: 24rpx;
  color: #333333;
  word-break: break-all;
}

.info-value.primary {
  color: #3b82f6;
  font-weight: 500;
}

.info-value.status {
  padding: 2rpx 12rpx;
  border-radius: 8rpx;
  font-size: 22rpx;
}

.info-value.status-ACTIVE {
  background: #d1fae5;
  color: #059669;
}

.info-value.status-LOST {
  background: #fee2e2;
  color: #dc2626;
}

.info-value.status-FOUND {
  background: #dbeafe;
  color: #2563eb;
}

/* 描述卡片 */
.desc-card {
  background: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 30rpx;
}

.desc-content {
  font-size: 28rpx;
  color: #666666;
  line-height: 1.6;
}

.location-content {
  font-size: 28rpx;
  color: #666666;
  line-height: 1.6;
  word-break: break-all;
}

/* 操作按钮 */
.actions {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.actions button {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 32rpx;
  border-radius: 16rpx;
}

.btn-secondary {
  background: #ffffff;
  color: #ef4444;
  border: 2rpx solid #ef4444;
}

/* 联系主人 */
.contact-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
}

.contact-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 24rpx;
}

.contact-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.contact-item {
  display: flex;
  align-items: center;
}

.contact-label {
  font-size: 28rpx;
  color: #666666;
}

.contact-value {
  font-size: 30rpx;
  color: #333333;
  flex: 1;
}

.call-btn {
  background: #10b981;
  color: #ffffff;
  font-size: 26rpx;
  padding: 12rpx 32rpx;
  border-radius: 30rpx;
  border: none;
}

.contact-hint {
  font-size: 28rpx;
  color: #999999;
}
</style>
