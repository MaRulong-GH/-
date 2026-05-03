<template>
  <view class="page">
    <view class="pet-card" v-if="cat">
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
              class="pet-photo photo-preview"
              @click.stop="onPreviewRegistrationPhoto(idx)"
            />
          </swiper-item>
        </swiper>
        <image
          v-else-if="registrationPhotoRelPaths.length === 1"
          :src="getImageUrl(registrationPhotoRelPaths[0])"
          mode="aspectFill"
          class="pet-photo photo-preview"
          @click.stop="onPreviewRegistrationPhoto(0)"
        />
        <view v-else class="pet-photo-placeholder">🐱</view>
        <view v-if="registrationPhotoRelPaths.length > 1" class="photo-count-tag">
          {{ registrationPhotoRelPaths.length }}张注册照
        </view>
      </view>
      <view class="card-content">
        <view class="info-section">
          <view class="section-title">猫咪信息</view>
          <view class="info-grid">
            <view class="info-item">
              <text class="info-label">猫咪ID</text>
              <text class="info-value">{{ cat.id }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">名称</text>
              <text class="info-value primary">{{ cat.name }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">品种</text>
              <text class="info-value">{{ cat.breed || '未知' }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">毛色</text>
              <text class="info-value">{{ cat.color || '未知' }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">性别</text>
              <text class="info-value">{{ genderText }}</text>
            </view>
            <view class="info-item">
              <text class="info-label">状态</text>
              <text class="info-value status" :class="'status-' + (cat.status || 'ACTIVE')">
                {{ statusText }}
              </text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <view class="desc-card" v-if="cat && cat.description">
      <view class="section-title">描述信息</view>
      <text class="desc-content">{{ cat.description }}</text>
    </view>

    <view class="desc-card" v-if="cat && (cat.address || (cat.latitude != null && cat.longitude != null))">
      <view class="section-title">位置信息</view>
      <view class="location-content" v-if="cat.address">{{ cat.address }}</view>
      <view class="location-content" v-else>
        {{ Number(cat.latitude).toFixed(6) }}, {{ Number(cat.longitude).toFixed(6) }}
      </view>
    </view>

    <!-- 联系主人（寻主识别结果进入，与犬只详情一致） -->
    <view class="contact-section" v-if="isFromSearch && cat">
      <view class="contact-title">联系主人</view>
      <view class="contact-list" v-if="cat.ownerPhone || cat.ownerEmail || cat.ownerName">
        <view class="contact-item" v-if="cat.ownerName">
          <text class="contact-label">姓名：</text>
          <text class="contact-value">{{ cat.ownerName }}</text>
        </view>
        <view class="contact-item" v-if="cat.ownerPhone">
          <text class="contact-label">电话：</text>
          <text class="contact-value">{{ cat.ownerPhone }}</text>
          <button class="call-btn" @click="makeCall">拨打</button>
        </view>
        <view class="contact-item" v-if="cat.ownerEmail">
          <text class="contact-label">邮箱：</text>
          <text class="contact-value">{{ cat.ownerEmail }}</text>
        </view>
      </view>
      <view class="contact-hint" v-else>主人暂未公开联系方式</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { getImageUrl } from '../../utils/request'
import { getCatDetail } from '../../api/cat'
import {
  collectRegistrationPhotoPaths,
  previewRegistrationPhotos
} from '../../utils/petDetailPhotos'

interface CatDetail {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  description?: string
  status?: string
  imagePath?: string
  imagePaths?: string[]
  latitude?: number
  longitude?: number
  address?: string
  ownerPhone?: string
  ownerName?: string
  ownerEmail?: string
}

const cat = ref<CatDetail | null>(null)
const catId = ref(0)
const isFromSearch = ref(false)

/** 寻主搜索结果里的多图路径（与犬只字段 dogImagePaths 对齐） */
function pickSearchImagePaths(sd: Record<string, unknown>): string[] {
  const paths = sd.dogImagePaths ?? sd.imagePaths
  if (Array.isArray(paths)) {
    const out: string[] = []
    for (const p of paths) {
      if (typeof p === 'string' && p.trim()) out.push(p.trim())
    }
    if (out.length) return out
  }
  const single = sd.dogImagePath ?? sd.imagePath
  if (typeof single === 'string' && single.trim()) return [single.trim()]
  return []
}

const registrationPhotoRelPaths = computed(() =>
  collectRegistrationPhotoPaths(cat.value?.imagePaths, cat.value?.imagePath)
)

const onPreviewRegistrationPhoto = (index: number) => {
  previewRegistrationPhotos(registrationPhotoRelPaths.value, index, getImageUrl)
}

const genderText = computed(() => {
  const map: Record<string, string> = {
    MALE: '公',
    FEMALE: '母',
    UNKNOWN: '未知'
  }
  return map[cat.value?.gender || 'UNKNOWN'] || '未知'
})

const statusText = computed(() => {
  const map: Record<string, string> = {
    ACTIVE: '正常',
    LOST: '走失',
    FOUND: '已找回',
    STRAY: '流浪'
  }
  return map[cat.value?.status || 'ACTIVE'] || '正常'
})

const makeCall = () => {
  if (cat.value?.ownerPhone) {
    uni.makePhoneCall({ phoneNumber: cat.value.ownerPhone })
  }
}

const loadDetail = async () => {
  if (!catId.value || isFromSearch.value) return
  try {
    const res: any = await getCatDetail(catId.value)
    const d = res?.data ?? res
    if (d && typeof d === 'object') {
      cat.value = {
        id: d.id,
        name: d.name,
        breed: d.breed,
        color: d.color,
        gender: d.gender,
        description: d.description,
        status: d.status,
        imagePaths: d.imagePaths,
        imagePath: d.imagePath,
        latitude: d.latitude,
        longitude: d.longitude,
        address: d.address
      }
    }
  } catch (e) {
    console.error('加载猫咪详情失败', e)
    uni.showToast({ title: '加载失败', icon: 'none' })
  }
}

onLoad((options) => {
  if (options?.id) {
    catId.value = parseInt(String(options.id), 10)
  }
  if (options?.from === 'search' && options?.searchData) {
    isFromSearch.value = true
    try {
      const searchData = JSON.parse(decodeURIComponent(options.searchData)) as Record<string, unknown>
      const searchPaths = pickSearchImagePaths(searchData)
      cat.value = {
        id: Number(searchData.dogId),
        name: String(searchData.dogName ?? ''),
        breed: typeof searchData.breed === 'string' ? searchData.breed : undefined,
        color: typeof searchData.color === 'string' ? searchData.color : undefined,
        gender: typeof searchData.gender === 'string' ? searchData.gender : 'UNKNOWN',
        description: typeof searchData.description === 'string' ? searchData.description : '',
        status: typeof searchData.status === 'string' ? searchData.status : 'ACTIVE',
        imagePaths: searchPaths.length ? searchPaths : undefined,
        imagePath: searchPaths[0] || '',
        latitude:
          searchData.latitude != null && searchData.latitude !== ''
            ? Number(searchData.latitude)
            : undefined,
        longitude:
          searchData.longitude != null && searchData.longitude !== ''
            ? Number(searchData.longitude)
            : undefined,
        address:
          (typeof searchData.dogAddress === 'string' && searchData.dogAddress) ||
          (typeof searchData.address === 'string' ? searchData.address : undefined),
        ownerPhone: typeof searchData.ownerPhone === 'string' ? searchData.ownerPhone : undefined,
        ownerName: typeof searchData.ownerName === 'string' ? searchData.ownerName : undefined,
        ownerEmail: typeof searchData.ownerEmail === 'string' ? searchData.ownerEmail : undefined
      }
    } catch (e) {
      console.error('解析搜索数据失败', e)
    }
  }

  if (options?.catData) {
    try {
      const raw = JSON.parse(decodeURIComponent(options.catData))
      cat.value = {
        id: raw.id,
        name: raw.name,
        breed: raw.breed,
        color: raw.color,
        gender: raw.gender,
        description: raw.description,
        status: raw.status,
        imagePaths: raw.imagePaths,
        imagePath: raw.imagePath,
        latitude: raw.latitude,
        longitude: raw.longitude,
        address: raw.address
      }
    } catch (e) {
      console.error('解析猫咪数据失败', e)
    }
  }
})

onMounted(() => {
  if (cat.value) return
  if (!catId.value) return
  if (isFromSearch.value) return
  loadDetail()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

.pet-card {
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

.pet-photo {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.photo-preview {
  cursor: pointer;
}

.pet-photo-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #fce7f3, #f9a8d4);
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

.info-value.status-STRAY {
  background: #fef3c7;
  color: #b45309;
}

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

/* 联系主人（寻主搜索结果） */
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
