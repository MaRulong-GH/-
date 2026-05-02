<template>
  <view class="page">
    <!-- 说明区域 -->
    <view class="intro-card">
      <view class="intro-icon">📷</view>
      <text class="intro-title">拍照寻找主人</text>
      <text class="intro-desc">上传或拍摄走失宠物的照片，系统将自动识别并匹配已注册的宠物信息</text>
    </view>

    <!-- 宠物类型（犬 / 猫） -->
    <view class="pet-kind-section">
      <text class="pet-kind-label">宠物类型</text>
      <view class="pet-kind-row">
        <view
          class="pet-kind-chip"
          :class="{ active: petKind === 'dog' }"
          @click="petKind = 'dog'"
        >
          <text class="pet-kind-text">狗狗</text>
        </view>
        <view
          class="pet-kind-chip"
          :class="{ active: petKind === 'cat' }"
          @click="petKind = 'cat'"
        >
          <text class="pet-kind-text">猫咪</text>
        </view>
      </view>
    </view>

    <!-- 定位状态 -->
    <view class="location-bar" v-if="locationText">
      <text class="location-icon">📍</text>
      <text class="location-text">{{ locationText }}</text>
    </view>
    <view class="location-bar locating" v-else-if="locating">
      <text class="location-icon">📍</text>
      <text class="location-text">正在获取位置信息...</text>
    </view>

    <!-- 上传区域 -->
    <view class="upload-section">
      <view class="upload-area" @click="chooseImage" v-if="!selectedImage">
        <view class="upload-icon-big">📷</view>
        <text class="upload-text">拍照或上传宠物照片</text>
        <text class="upload-hint">支持 JPG、PNG 格式，拍摄越清晰匹配越精准</text>
      </view>

      <view class="preview-area" v-else>
        <image class="preview-image" :src="selectedImage" mode="aspectFill" />
        <view class="preview-actions">
          <button class="btn-secondary" @click="chooseImage">重新选择</button>
          <button class="btn-primary" @click="startSearch" :loading="searching">
            {{ searching ? '识别中...' : '开始识别' }}
          </button>
        </view>
      </view>
    </view>

    <!-- 搜索结果（按主人分组） -->
    <view class="result-section" v-if="groupedResults.length > 0">
      <view class="result-title">识别结果（{{ groupedResults.length }}位主人）</view>

      <view class="owner-group" v-for="(group, gi) in groupedResults" :key="gi">
        <!-- 主人信息卡片 -->
        <view class="owner-card">
          <view class="owner-header">
            <view class="owner-avatar">
              <text class="avatar-char">{{ (group.ownerName || '?').charAt(0) }}</text>
            </view>
            <view class="owner-meta">
              <text class="owner-name">{{ group.ownerName || '未知主人' }}</text>
              <text class="owner-similarity">最高匹配 {{ formatSimilarity(group.maxSimilarity) }}</text>
            </view>
          </view>
          <view class="owner-contacts">
            <view class="contact-row" v-if="group.ownerPhone">
              <text class="contact-label">电话</text>
              <text class="contact-val primary">{{ group.ownerPhone }}</text>
            </view>
            <view class="contact-row" v-if="group.ownerEmail">
              <text class="contact-label">邮箱</text>
              <text class="contact-val">{{ group.ownerEmail }}</text>
            </view>
            <view class="contact-row" v-if="group.ownerAddress">
              <text class="contact-label">地址</text>
              <text class="contact-val">{{ group.ownerAddress }}</text>
            </view>
          </view>
        </view>

        <!-- 该主人名下的宠物列表（接口字段仍为 dogs，猫寻主时存的是猫档案） -->
        <view class="dog-list-under-owner">
          <view
            class="dog-card-vertical"
            v-for="dog in group.dogs"
            :key="dog.dogId"
            @click="viewGroupDogDetail(group, dog)"
          >
            <!-- 图片区域：多张时用 swiper 轮播，单张时直接展示 -->
            <view class="card-images">
              <swiper
                v-if="getDogImages(dog).length > 1"
                class="dog-swiper"
                :indicator-dots="true"
                :autoplay="false"
                indicator-color="rgba(255,255,255,0.4)"
                indicator-active-color="#ffffff"
              >
                <swiper-item v-for="(img, idx) in getDogImages(dog)" :key="idx">
                  <image
                    :src="getImageUrl(img)"
                    mode="aspectFill"
                    class="dog-photo-full"
                    @error="handleImageError"
                  />
                </swiper-item>
              </swiper>
              <image
                v-else-if="getDogImages(dog).length === 1"
                :src="getImageUrl(getDogImages(dog)[0])"
                mode="aspectFill"
                class="dog-photo-full"
                @error="handleImageError"
              />
              <view v-else class="dog-photo-placeholder-full">{{ resultPetEmoji }}</view>
              <view class="similarity-tag">
                {{ formatSimilarity(dog.similarity) }}
              </view>
              <view class="photo-count-tag" v-if="getDogImages(dog).length > 1">
                {{ getDogImages(dog).length }}张注册照
              </view>
            </view>
            <view class="card-content">
              <view class="info-grid">
                <view class="info-item">
                  <text class="info-label">名称</text>
                  <text class="info-value primary">{{ dog.dogName || '未命名' }}</text>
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
                  <text class="info-label">状态</text>
                  <text class="info-value status" :class="'status-' + (dog.status || 'ACTIVE')">
                    {{ statusText(dog.status) }}
                  </text>
                </view>
                <view class="info-item" v-if="dog.dogAddress">
                  <text class="info-label">地址</text>
                  <text class="info-value">{{ dog.dogAddress }}</text>
                </view>
              </view>
            </view>
          </view>
        </view>
      </view>
    </view>

    <!-- 自动登记流浪宠物提示 -->
    <view class="stray-registered" v-if="strayRegistered && strayDog">
      <view class="stray-card">
        <view class="stray-icon">🐾</view>
        <text class="stray-title">{{ lastPetKind === 'cat' ? '已自动登记为流浪猫' : '已自动登记为流浪宠物' }}</text>
        <text class="stray-desc">
          系统未找到高度匹配的{{ lastPetKind === 'cat' ? '猫咪' : '宠物' }}，已自动登记入库，方便日后主人寻找。
        </text>
        <view class="stray-info">
          <view class="stray-info-row">
            <text class="stray-label">{{ lastPetKind === 'cat' ? '猫咪编号' : '宠物编号' }}</text>
            <text class="stray-value">{{ strayDisplayId }}</text>
          </view>
          <view class="stray-info-row">
            <text class="stray-label">{{ lastPetKind === 'cat' ? '登记名称' : '登记名称' }}</text>
            <text class="stray-value highlight">{{ strayDisplayName }}</text>
          </view>
          <view class="stray-info-row" v-if="strayDog.address">
            <text class="stray-label">发现地点</text>
            <text class="stray-value">{{ strayDog.address }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 流浪猫自动登记失败（如数据库未允许 user_id 为空） -->
    <view class="stray-error-card" v-if="searched && strayRegisterError">
      <text class="stray-error-title">流浪猫登记未成功</text>
      <text class="stray-error-text">{{ strayRegisterError }}</text>
      <text class="stray-error-hint">请确认已执行库迁移 V17（cats.user_id 可为 NULL），并检查 ai-service Milvus 是否正常。</text>
    </view>

    <!-- 无结果提示（非自动登记的情况） -->
    <view class="no-result" v-if="searched && groupedResults.length === 0 && !strayRegistered && !strayRegisterError">
      <view class="no-result-icon">😔</view>
      <text class="no-result-text">未找到匹配的宠物</text>
      <text class="no-result-hint">请尝试上传更清晰的照片</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { searchByImage, searchCatByImage } from '../../api/search'
import { getImageUrl } from '../../utils/request'
import { get } from '../../utils/request'

interface DogItem {
  dogId: number
  dogName: string
  breed?: string
  color?: string
  status?: string
  dogImagePath?: string
  dogImagePaths?: string[]
  similarity: number
  dogAddress?: string
}

interface OwnerGroup {
  ownerId?: number
  ownerName?: string
  ownerPhone?: string
  ownerEmail?: string
  ownerAddress?: string
  maxSimilarity: number
  dogs: DogItem[]
}

interface SearchResult {
  dogId: number
  dogName: string
  breed?: string
  color?: string
  status?: string
  dogImagePath?: string
  dogImagePaths?: string[]
  similarity: number
  dogAddress?: string
  ownerId?: number
  ownerName?: string
  ownerPhone?: string
  ownerEmail?: string
  ownerAddress?: string
}

const petKind = ref<'dog' | 'cat'>('dog')
/** 最近一次搜索接口返回的 petKind，用于流浪提示文案 */
const lastPetKind = ref<'dog' | 'cat'>('dog')

const selectedImage = ref('')
const searching = ref(false)
const searched = ref(false)
const searchResults = ref<SearchResult[]>([])
const groupedResults = ref<OwnerGroup[]>([])
const strayRegistered = ref(false)
const strayDog = ref<{ dogId: number; dogName: string; address?: string; catId?: number; catName?: string } | null>(
  null
)
const strayRegisterError = ref('')

const strayDisplayId = computed(() => {
  const s = strayDog.value
  if (!s) return ''
  if (lastPetKind.value === 'cat' && s.catId != null) return String(s.catId)
  return String(s.dogId)
})

const strayDisplayName = computed(() => {
  const s = strayDog.value
  if (!s) return ''
  if (lastPetKind.value === 'cat' && s.catName) return s.catName
  return s.dogName
})

const locating = ref(false)
const latitude = ref<number | null>(null)
const longitude = ref<number | null>(null)
const locationText = ref('')

const resultPetEmoji = computed(() => (lastPetKind.value === 'cat' ? '🐱' : '🐕'))

// 页面加载时自动获取位置
onMounted(() => {
  autoLocate()
})

const autoLocate = () => {
  locating.value = true
  uni.getLocation({
    type: 'gcj02',
    success: (pos) => {
      latitude.value = pos.latitude
      longitude.value = pos.longitude
      reverseGeocode(pos.latitude, pos.longitude)
    },
    fail: () => {
      if (typeof navigator !== 'undefined' && navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
          (pos) => {
            latitude.value = pos.coords.latitude
            longitude.value = pos.coords.longitude
            reverseGeocode(pos.coords.latitude, pos.coords.longitude)
          },
          () => {
            locating.value = false
            locationText.value = ''
          },
          { enableHighAccuracy: true, timeout: 10000 }
        )
      } else {
        locating.value = false
      }
    }
  })
}

const reverseGeocode = async (lat: number, lng: number) => {
  try {
    const res: any = await get('/geocode/reverse', { lat, lng }, { showLoading: false, showError: false })
    if (res.data) {
      const r = res.data
      locationText.value = r.address || r.formatted_addresses?.recommend || `${lat.toFixed(4)}, ${lng.toFixed(4)}`
    } else {
      locationText.value = `${lat.toFixed(4)}, ${lng.toFixed(4)}`
    }
  } catch {
    locationText.value = `${lat.toFixed(4)}, ${lng.toFixed(4)}`
  } finally {
    locating.value = false
  }
}

const statusText = (status?: string) => {
  const map: Record<string, string> = {
    'ACTIVE': '正常',
    'LOST': '走失',
    'FOUND': '已找回',
    'STRAY': '流浪'
  }
  return map[status || 'ACTIVE'] || '正常'
}

const chooseImage = () => {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    sourceType: ['album', 'camera'],
    success: (res) => {
      selectedImage.value = res.tempFilePaths[0]
      searched.value = false
      searchResults.value = []
      groupedResults.value = []
      strayRegistered.value = false
      strayDog.value = null
      strayRegisterError.value = ''
    }
  })
}

const startSearch = async () => {
  if (!selectedImage.value) {
    uni.showToast({ title: '请先选择图片', icon: 'none' })
    return
  }

  searching.value = true
  searched.value = false
  strayRegistered.value = false
  strayDog.value = null
  strayRegisterError.value = ''

  try {
    const res =
      petKind.value === 'cat'
        ? await searchCatByImage(
            selectedImage.value,
            10,
            latitude.value ?? undefined,
            longitude.value ?? undefined,
            locationText.value || undefined
          )
        : await searchByImage(
            selectedImage.value,
            10,
            latitude.value ?? undefined,
            longitude.value ?? undefined,
            locationText.value || undefined
          )
    const data = res.data || {}
    lastPetKind.value = (data.petKind as 'dog' | 'cat') || petKind.value
    const results = data.results || []
    searchResults.value = results
    groupedResults.value = data.groupedResults || []
    searched.value = true

    strayRegisterError.value = typeof data.strayRegisterError === 'string' ? data.strayRegisterError : ''
    if (strayRegisterError.value) {
      uni.showToast({ title: strayRegisterError.value, icon: 'none', duration: 3200 })
    } else if (data.strayRegistered && data.strayDog) {
      strayRegistered.value = true
      const sd = data.strayDog as { dogId: number; dogName: string; address?: string; catId?: number; catName?: string }
      const sc = data.strayCat as { catId?: number; catName?: string; address?: string } | undefined
      strayDog.value = {
        ...sd,
        catId: sc?.catId ?? sd.catId ?? sd.dogId,
        catName: sc?.catName ?? sd.catName ?? sd.dogName,
        address: sc?.address ?? sd.address
      }
      uni.showToast({
        title: lastPetKind.value === 'cat' ? '已自动登记为流浪猫' : '已自动登记为流浪宠物',
        icon: 'none',
        duration: 2500
      })
    } else if (groupedResults.value.length > 0) {
      const dogCount = groupedResults.value.reduce((s, g) => s + g.dogs.length, 0)
      uni.showToast({ title: `匹配${dogCount}只，${groupedResults.value.length}位主人`, icon: 'none' })
    }
  } catch (error) {
    console.error('搜索失败', error)
    searched.value = true
  } finally {
    searching.value = false
  }
}

// 图片加载错误处理
const handleImageError = (e: any) => {
  console.error('图片加载失败:', e)
}

const getDogImages = (dog: DogItem): string[] => {
  if (dog.dogImagePaths && dog.dogImagePaths.length > 0) {
    return dog.dogImagePaths
  }
  if (dog.dogImagePath) {
    return [dog.dogImagePath]
  }
  return []
}

const formatSimilarity = (val?: number) => {
  if (val == null || Number.isNaN(Number(val))) return '0.00%'
  return (Number(val) * 100).toFixed(2) + '%'
}

const viewGroupDogDetail = (group: OwnerGroup, dog: DogItem) => {
  const merged: SearchResult = {
    ...dog,
    ownerId: group.ownerId,
    ownerName: group.ownerName,
    ownerPhone: group.ownerPhone,
    ownerEmail: group.ownerEmail,
    ownerAddress: group.ownerAddress,
  }
  const searchData = encodeURIComponent(JSON.stringify(merged))
  if (lastPetKind.value === 'cat') {
    const catPayload = {
      id: dog.dogId,
      name: dog.dogName,
      breed: dog.breed || '',
      color: dog.color || '',
      gender: 'UNKNOWN',
      status: dog.status || 'ACTIVE',
      birthDate: '',
      description: '',
      latitude: null,
      longitude: null,
      address: dog.dogAddress || '',
      imagePath: dog.dogImagePath,
      imagePaths: dog.dogImagePaths
    }
    const catData = encodeURIComponent(JSON.stringify(catPayload))
    uni.navigateTo({
      url: `/pages/cat/edit?id=${dog.dogId}&catData=${catData}`
    })
    return
  }
  uni.navigateTo({
    url: `/pages/dog/detail?id=${dog.dogId}&from=search&searchData=${searchData}`
  })
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

/* 介绍卡片 */
.intro-card {
  background: linear-gradient(135deg, #f59e0b, #d97706);
  border-radius: 20rpx;
  padding: 40rpx;
  text-align: center;
  margin-bottom: 30rpx;
}

.intro-icon {
  font-size: 60rpx;
  margin-bottom: 16rpx;
}

.intro-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #ffffff;
  display: block;
  margin-bottom: 12rpx;
}

.intro-desc {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.9);
  line-height: 1.6;
}

.pet-kind-section {
  background: #ffffff;
  border-radius: 16rpx;
  padding: 24rpx 28rpx;
  margin-bottom: 20rpx;
}

.pet-kind-label {
  font-size: 28rpx;
  color: #333333;
  font-weight: 600;
  display: block;
  margin-bottom: 16rpx;
}

.pet-kind-row {
  display: flex;
  gap: 20rpx;
}

.pet-kind-chip {
  flex: 1;
  text-align: center;
  padding: 22rpx 0;
  border-radius: 14rpx;
  background: #f3f4f6;
  border: 3rpx solid transparent;
}

.pet-kind-chip.active {
  background: #eff6ff;
  border-color: #3b82f6;
}

.pet-kind-text {
  font-size: 30rpx;
  color: #666666;
  font-weight: 500;
}

.pet-kind-chip.active .pet-kind-text {
  color: #2563eb;
  font-weight: 600;
}

/* 定位状态栏 */
.location-bar {
  display: flex;
  align-items: center;
  background: #ffffff;
  border-radius: 12rpx;
  padding: 16rpx 24rpx;
  margin-bottom: 20rpx;
  gap: 10rpx;
}

.location-bar.locating {
  opacity: 0.6;
}

.location-icon {
  font-size: 28rpx;
}

.location-text {
  font-size: 24rpx;
  color: #666666;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 上传区域 */
.upload-section {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
}

.upload-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400rpx;
  border: 4rpx dashed #3b82f6;
  border-radius: 16rpx;
  background: #f0f7ff;
}

.upload-icon-big {
  font-size: 80rpx;
  margin-bottom: 16rpx;
}

.upload-text {
  font-size: 30rpx;
  color: #666666;
  margin-bottom: 8rpx;
}

.upload-hint {
  font-size: 24rpx;
  color: #999999;
}

/* 预览区域 */
.preview-area {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.preview-image {
  width: 100%;
  height: 400rpx;
  border-radius: 16rpx;
  margin-bottom: 30rpx;
}

.preview-actions {
  display: flex;
  gap: 24rpx;
  width: 100%;
}

.preview-actions button {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  font-size: 32rpx;
  font-weight: 500;
  border-radius: 48rpx;
}

.preview-actions button::after {
  border: none;
}

.preview-actions .btn-secondary {
  background: #f3f4f6;
  color: #666666;
  border: none;
}

.preview-actions .btn-secondary:active {
  background: #e5e7eb;
}

.preview-actions .btn-primary {
  box-shadow: 0 8rpx 20rpx rgba(59, 130, 246, 0.3);
}

/* 搜索结果 */
.result-section {
  margin-bottom: 30rpx;
}

.result-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333333;
  margin-bottom: 24rpx;
}

/* 按主人分组 */
.owner-group {
  margin-bottom: 36rpx;
}

.owner-card {
  background: linear-gradient(135deg, #eff6ff, #dbeafe);
  border-radius: 20rpx;
  padding: 28rpx 30rpx;
  border: 2rpx solid #93c5fd;
}

.owner-header {
  display: flex;
  align-items: center;
  gap: 20rpx;
  margin-bottom: 20rpx;
}

.owner-avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar-char {
  font-size: 36rpx;
  color: #ffffff;
  font-weight: bold;
}

.owner-meta {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}

.owner-name {
  font-size: 32rpx;
  font-weight: 600;
  color: #1e3a5f;
}

.owner-similarity {
  font-size: 24rpx;
  color: #3b82f6;
  font-weight: 500;
}

.owner-contacts {
  background: rgba(255, 255, 255, 0.7);
  border-radius: 12rpx;
  padding: 16rpx 20rpx;
}

.contact-row {
  display: flex;
  align-items: center;
  padding: 8rpx 0;
  border-bottom: 1rpx solid rgba(59, 130, 246, 0.1);
}

.contact-row:last-child {
  border-bottom: none;
}

.contact-label {
  font-size: 24rpx;
  color: #6b7280;
  min-width: 80rpx;
  flex-shrink: 0;
}

.contact-val {
  font-size: 26rpx;
  color: #333333;
  word-break: break-all;
}

.contact-val.primary {
  color: #3b82f6;
  font-weight: 500;
}

/* 主人名下犬只列表 */
.dog-list-under-owner {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  margin-top: 16rpx;
  padding-left: 16rpx;
  border-left: 6rpx solid #93c5fd;
}

.dog-card-vertical {
  background: #ffffff;
  border-radius: 16rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.06);
}

.card-images {
  width: 100%;
  height: 360rpx;
  position: relative;
}

.dog-swiper {
  width: 100%;
  height: 360rpx;
}

.dog-photo-full {
  width: 100%;
  height: 360rpx;
  object-fit: cover;
}

.dog-photo-placeholder-full {
  width: 100%;
  height: 360rpx;
  background: linear-gradient(135deg, #e0f2fe, #bae6fd);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 96rpx;
}

.similarity-tag {
  position: absolute;
  top: 12rpx;
  left: 12rpx;
  background: linear-gradient(135deg, #10b981, #059669);
  color: #ffffff;
  font-size: 22rpx;
  font-weight: bold;
  padding: 6rpx 14rpx;
  border-radius: 16rpx;
  z-index: 2;
}

.photo-count-tag {
  position: absolute;
  top: 12rpx;
  right: 12rpx;
  background: rgba(0, 0, 0, 0.5);
  color: #ffffff;
  font-size: 20rpx;
  padding: 4rpx 12rpx;
  border-radius: 12rpx;
  z-index: 2;
}

.card-content {
  padding: 20rpx 24rpx;
}

.info-grid {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.info-item {
  display: flex;
  align-items: baseline;
}

.info-label {
  font-size: 22rpx;
  color: #999999;
  min-width: 80rpx;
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

/* 流浪宠物自动登记卡片 */
.stray-registered {
  margin-bottom: 30rpx;
}

.stray-card {
  background: linear-gradient(135deg, #fef3c7, #fde68a);
  border-radius: 20rpx;
  padding: 40rpx;
  text-align: center;
  border: 2rpx solid #f59e0b;
}

.stray-icon {
  font-size: 72rpx;
  margin-bottom: 16rpx;
}

.stray-title {
  display: block;
  font-size: 34rpx;
  font-weight: bold;
  color: #92400e;
  margin-bottom: 16rpx;
}

.stray-desc {
  display: block;
  font-size: 26rpx;
  color: #78350f;
  line-height: 1.6;
  margin-bottom: 24rpx;
}

.stray-info {
  background: rgba(255, 255, 255, 0.7);
  border-radius: 12rpx;
  padding: 20rpx 24rpx;
  text-align: left;
}

.stray-info-row {
  display: flex;
  align-items: center;
  padding: 10rpx 0;
  border-bottom: 1rpx solid rgba(245, 158, 11, 0.2);
}

.stray-info-row:last-child {
  border-bottom: none;
}

.stray-label {
  font-size: 24rpx;
  color: #92400e;
  min-width: 140rpx;
  flex-shrink: 0;
}

.stray-value {
  font-size: 26rpx;
  color: #78350f;
  font-weight: 500;
}

.stray-value.highlight {
  color: #d97706;
  font-weight: bold;
}

.stray-error-card {
  background: #fef2f2;
  border: 2rpx solid #fecaca;
  border-radius: 20rpx;
  padding: 28rpx 32rpx;
  margin-bottom: 30rpx;
}

.stray-error-title {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
  color: #b91c1c;
  margin-bottom: 12rpx;
}

.stray-error-text {
  display: block;
  font-size: 26rpx;
  color: #7f1d1d;
  line-height: 1.5;
  margin-bottom: 12rpx;
}

.stray-error-hint {
  display: block;
  font-size: 24rpx;
  color: #991b1b;
  line-height: 1.5;
  opacity: 0.9;
}

/* 无结果 */
.no-result {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 80rpx 0;
}

.no-result-icon {
  font-size: 100rpx;
  margin-bottom: 24rpx;
}

.no-result-text {
  font-size: 32rpx;
  color: #666666;
  margin-bottom: 12rpx;
}

.no-result-hint {
  font-size: 26rpx;
  color: #999999;
}
</style>
