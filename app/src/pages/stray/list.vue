<template>
  <view class="page">
    <!-- Tab 切换 -->
    <view class="tab-bar">
      <view class="tab-item" :class="{ active: activeTab === 'all' }" @click="switchTab('all')">
        <text class="tab-text">全部</text>
      </view>
      <view class="tab-item" :class="{ active: activeTab === 'nearby' }" @click="switchTab('nearby')">
        <text class="tab-text">附近</text>
      </view>
    </view>

    <view class="kind-tabs">
      <view
        class="kind-tab"
        :class="{ active: petKind === 'dog' }"
        @click="setPetKind('dog')"
      >
        狗狗
      </view>
      <view
        class="kind-tab"
        :class="{ active: petKind === 'cat' }"
        @click="setPetKind('cat')"
      >
        猫猫
      </view>
    </view>

    <!-- 搜索栏（全部 Tab） -->
    <view class="search-bar" v-if="activeTab === 'all'">
      <input
        class="search-input"
        type="text"
        v-model="keyword"
        placeholder="搜索名称、品种、地址..."
        @confirm="doSearch"
      />
      <view class="search-btn" @click="doSearch">
        <text class="search-btn-text">搜索</text>
      </view>
    </view>

    <!-- 附近定位状态 -->
    <view class="location-bar" v-if="activeTab === 'nearby'">
      <view class="location-info-row" v-if="locationReady">
        <text class="location-icon-text">📍</text>
        <text class="location-address">{{ locationText || '已定位' }}</text>
        <view class="location-actions">
          <view class="refresh-btn map-btn" @click="pickLocationAndSearch">
            <text class="refresh-text map-btn-text">地图选点搜索</text>
          </view>
          <view class="refresh-btn" @click="relocate">
            <text class="refresh-text">重新获取并搜索</text>
          </view>
        </view>
      </view>
      <view class="location-info-row" v-else-if="locating">
        <text class="location-icon-text">📍</text>
        <text class="location-address">正在获取位置...</text>
      </view>
      <view class="location-info-row" v-else>
        <text class="location-icon-text">📍</text>
        <text class="location-address">尚未获取位置</text>
        <view class="location-actions">
          <view class="refresh-btn map-btn" @click="pickLocationAndSearch">
            <text class="refresh-text map-btn-text">地图选点搜索</text>
          </view>
          <view class="refresh-btn" @click="relocate">
            <text class="refresh-text">获取位置并搜索</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 列表 -->
    <view class="dog-list" v-if="list.length > 0">
      <view class="dog-card" v-for="item in list" :key="item.id" @click="viewDetail(item)">
        <text class="distance-top-right" v-if="item.distance != null">{{ formatDistance(item.distance) }}</text>
        <view class="card-image">
          <image v-if="item.imagePath" :src="getImageUrl(item.imagePath)" mode="aspectFill" class="dog-photo" />
          <view v-else class="dog-photo-placeholder">{{ petKind === 'dog' ? '🐕' : '🐱' }}</view>
        </view>
        <view class="card-content">
          <text class="dog-name">{{ item.name }}</text>
          <view class="info-row">
            <text class="info-tag breed" v-if="item.breed && item.breed !== '未知'">{{ item.breed }}</text>
            <text class="info-tag color" v-if="item.color && item.color !== '未知'">{{ item.color }}</text>
          </view>
          <text class="dog-address" v-if="item.address">📍 {{ item.address }}</text>
          <view class="bottom-row">
            <text class="dog-time">{{ formatTime(item.createdAt) }}</text>
          </view>
        </view>
        <view class="card-arrow">›</view>
      </view>
    </view>

    <!-- 空状态 -->
    <view class="empty-state" v-else-if="!loading">
      <view class="empty-icon">🐾</view>
      <text class="empty-text" v-if="activeTab === 'nearby' && !locationReady">请先允许定位权限</text>
      <text class="empty-text" v-else>{{ petKind === 'dog' ? '暂无流浪犬记录' : '暂无流浪猫记录' }}</text>
    </view>

    <!-- 加载中 -->
    <view class="loading-state" v-if="loading">
      <text class="loading-text">加载中...</text>
    </view>

    <!-- 分页（全部 Tab） -->
    <view class="pagination-footer" v-if="activeTab === 'all' && list.length > 0">
      <view v-if="loadingMore" class="load-more">
        <text class="load-more-text">加载中...</text>
      </view>
      <view v-else-if="hasMore" class="load-more load-more-btn" @click="loadMore">
        <text class="load-more-text">加载更多</text>
      </view>
      <view v-else class="load-more no-more">
        <text class="load-more-text">共 {{ total }} 条，没有更多了</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { onReachBottom } from '@dcloudio/uni-app'
import {
  getStrayDogsPage,
  getNearbyStrayDogs,
  getStrayCatsPage,
  getNearbyStrayCats,
  type StrayDogItem
} from '../../api/stray'
import { getImageUrl, get } from '../../utils/request'
import { getUniLocation, onGetLocationFail } from '../../utils/locationPermission'

type PetKind = 'dog' | 'cat'
const petKind = ref<PetKind>('dog')
const activeTab = ref<'all' | 'nearby'>('all')
const keyword = ref('')
const list = ref<StrayDogItem[]>([])
const loading = ref(false)
const loadingMore = ref(false)
const page = ref(1)
const total = ref(0)
const hasMore = ref(true)
const PAGE_SIZE = 10

const locating = ref(false)
const locationReady = ref(false)
const userLat = ref<number | null>(null)
const userLng = ref<number | null>(null)
const locationText = ref('')

const setPetKind = (kind: PetKind) => {
  if (petKind.value === kind) return
  petKind.value = kind
  list.value = []
  page.value = 1
  hasMore.value = true
  if (activeTab.value === 'all') {
    loadAll()
  } else if (locationReady.value) {
    loadNearby()
  }
}

const switchTab = (tab: 'all' | 'nearby') => {
  if (activeTab.value === tab) return
  activeTab.value = tab
  list.value = []
  if (tab === 'all') {
    loadAll()
  } else {
    if (locationReady.value) {
      loadNearby()
    } else {
      autoLocate('nearby')
    }
  }
}

const doSearch = () => {
  page.value = 1
  hasMore.value = true
  loadAll()
}

const buildPageParams = (p: number) => {
  const params: Record<string, any> = { page: p, size: PAGE_SIZE }
  if (keyword.value) params.keyword = keyword.value
  if (userLat.value != null) params.latitude = userLat.value
  if (userLng.value != null) params.longitude = userLng.value
  return params
}

const loadAll = async () => {
  page.value = 1
  hasMore.value = true
  loading.value = true
  try {
    const res =
      petKind.value === 'dog'
        ? await getStrayDogsPage(buildPageParams(1))
        : await getStrayCatsPage(buildPageParams(1))
    const data = res.data
    if (data && Array.isArray(data.records)) {
      list.value = data.records
      total.value = data.total ?? 0
      hasMore.value = list.value.length < total.value
    } else {
      list.value = []
      total.value = 0
      hasMore.value = false
    }
  } catch {
    list.value = []
  } finally {
    loading.value = false
  }
}

const loadMore = async () => {
  if (!hasMore.value || loadingMore.value) return
  loadingMore.value = true
  try {
    const nextPage = page.value + 1
    const res =
      petKind.value === 'dog'
        ? await getStrayDogsPage(buildPageParams(nextPage))
        : await getStrayCatsPage(buildPageParams(nextPage))
    const data = res.data
    if (data && Array.isArray(data.records)) {
      list.value = list.value.concat(data.records)
      total.value = data.total ?? total.value
      page.value = nextPage
      hasMore.value = list.value.length < total.value
    } else {
      hasMore.value = false
    }
  } catch { /* ignore */ } finally {
    loadingMore.value = false
  }
}

const loadNearby = async () => {
  if (userLat.value == null || userLng.value == null) return
  loading.value = true
  try {
    const res =
      petKind.value === 'dog'
        ? await getNearbyStrayDogs({ latitude: userLat.value, longitude: userLng.value, radiusKm: 50, limit: 50 })
        : await getNearbyStrayCats({ latitude: userLat.value, longitude: userLng.value, radiusKm: 50, limit: 50 })
    list.value = res.data || []
  } catch {
    list.value = []
  } finally {
    loading.value = false
  }
}

const autoLocate = (thenLoad?: 'nearby' | 'all') => {
  locating.value = true
  locationReady.value = false
  getUniLocation()
    .then((pos) => {
      userLat.value = pos.latitude
      userLng.value = pos.longitude
      locationReady.value = true
      reverseGeocode(pos.latitude, pos.longitude)
      if (thenLoad === 'nearby') loadNearby()
      else if (thenLoad === 'all') loadAll()
    })
    .catch((err: { errMsg?: string }) => {
      locating.value = false
      if (thenLoad === 'all') loadAll()
      if (thenLoad === 'nearby') onGetLocationFail(err)
    })
}

const reverseGeocode = async (lat: number, lng: number) => {
  try {
    const res: any = await get('/geocode/reverse', { lat, lng }, { showLoading: false, showError: false })
    locationText.value = res.data?.address || res.data?.formatted_addresses?.recommend || `${lat.toFixed(4)}, ${lng.toFixed(4)}`
  } catch {
    locationText.value = `${lat.toFixed(4)}, ${lng.toFixed(4)}`
  } finally {
    locating.value = false
  }
}

const relocate = () => {
  list.value = []
  autoLocate('nearby')
}

const pickLocationAndSearch = () => {
  uni.chooseLocation({
    useSecureNetwork: true,
    success: (res: any) => {
      const raw = res?.data || res
      let lat = raw.latitude ?? raw.lat
      let lng = raw.longitude ?? raw.lng
      if (lat == null || lng == null) {
        uni.showToast({ title: '未获取到选点坐标', icon: 'none' })
        return
      }

      lat = typeof lat === 'string' ? parseFloat(lat) : lat
      lng = typeof lng === 'string' ? parseFloat(lng) : lng
      if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
        uni.showToast({ title: '选点坐标无效', icon: 'none' })
        return
      }

      userLat.value = lat
      userLng.value = lng
      locationReady.value = true

      const name = (raw.name || '').trim()
      const addr = (raw.address || '').trim()
      locationText.value = name && addr ? `${name}（${addr}）` : (addr || name || `${lat.toFixed(4)}, ${lng.toFixed(4)}`)

      reverseGeocode(lat, lng)
      loadNearby()
    },
    fail: (err: any) => {
      if (err && err.errMsg && !err.errMsg.includes('cancel')) {
        uni.showToast({ title: '地图选点失败', icon: 'none' })
      }
    }
  })
}

const formatTime = (dateStr?: string) => {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const now = new Date()
  const diffMs = now.getTime() - d.getTime()
  const diffMin = Math.floor(diffMs / 60000)
  if (diffMin < 1) return '刚刚'
  if (diffMin < 60) return `${diffMin}分钟前`
  const diffHour = Math.floor(diffMin / 60)
  if (diffHour < 24) return `${diffHour}小时前`
  const diffDay = Math.floor(diffHour / 24)
  if (diffDay < 30) return `${diffDay}天前`
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

const formatDistance = (km: number) => {
  if (km < 1) return `${Math.round(km * 1000)}m`
  return `${km.toFixed(1)}km`
}

const viewDetail = (item: StrayDogItem) => {
  const payload = {
    id: item.id,
    name: item.name,
    breed: item.breed,
    color: item.color,
    gender: item.gender,
    description: item.description,
    status: item.status,
    imagePath: item.imagePath,
    address: item.address,
    latitude: item.latitude,
    longitude: item.longitude
  }
  const encoded = encodeURIComponent(JSON.stringify(payload))
  if (petKind.value === 'dog') {
    uni.navigateTo({ url: `/pages/dog/detail?id=${item.id}&dogData=${encoded}&from=stray` })
  } else {
    uni.navigateTo({ url: `/pages/cat/detail?id=${item.id}&catData=${encoded}&from=stray` })
  }
}

onMounted(() => {
  autoLocate('all')
})

onReachBottom(() => {
  if (activeTab.value === 'all' && hasMore.value && !loading.value && !loadingMore.value) {
    loadMore()
  }
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 40rpx;
}

/* Tab 栏 */
.tab-bar {
  display: flex;
  background: #ffffff;
  padding: 0 30rpx;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.04);
}

.tab-item {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  position: relative;
}

.tab-item.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 30%;
  right: 30%;
  height: 6rpx;
  background: #3b82f6;
  border-radius: 3rpx;
}

.tab-text {
  font-size: 30rpx;
  color: #666666;
  font-weight: 500;
}

.tab-item.active .tab-text {
  color: #3b82f6;
  font-weight: 600;
}

.kind-tabs {
  display: flex;
  background: #e5e7eb;
  border-radius: 16rpx;
  padding: 6rpx;
  margin: 20rpx 30rpx 16rpx;
}

.kind-tab {
  flex: 1;
  text-align: center;
  font-size: 28rpx;
  font-weight: 500;
  color: #6b7280;
  padding: 18rpx 0;
  border-radius: 12rpx;
}

.kind-tab.active {
  background: #ffffff;
  color: #2563eb;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.06);
}

/* 搜索栏 */
.search-bar {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 20rpx 30rpx;
  background: #ffffff;
}

.search-input {
  flex: 1;
  height: 80rpx;
  background: #f5f7fa;
  border-radius: 40rpx;
  padding: 0 30rpx;
  font-size: 28rpx;
}

.search-btn {
  padding: 0 30rpx;
  height: 80rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 40rpx;
}

.search-btn-text {
  color: #ffffff;
  font-size: 28rpx;
  font-weight: 500;
}

/* 定位状态 */
.location-bar {
  background: #ffffff;
  padding: 20rpx 30rpx;
}

.location-info-row {
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.location-actions {
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.location-icon-text {
  font-size: 28rpx;
}

.location-address {
  flex: 1;
  font-size: 26rpx;
  color: #666666;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.refresh-btn {
  padding: 8rpx 24rpx;
  background: #eff6ff;
  border-radius: 24rpx;
}

.map-btn {
  background: #ecfdf5;
}

.refresh-text {
  font-size: 24rpx;
  color: #3b82f6;
  font-weight: 500;
}

.map-btn-text {
  color: #059669;
}

/* 列表 */
.dog-list {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  padding: 20rpx 30rpx;
}

.dog-card {
  display: flex;
  background: #ffffff;
  border-radius: 16rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.06);
  position: relative;
}

.distance-top-right {
  position: absolute;
  top: 16rpx;
  right: 44rpx;
  font-size: 24rpx;
  color: #f59e0b;
  font-weight: 700;
  background: #fffbeb;
  border: 1rpx solid #fde68a;
  padding: 4rpx 14rpx;
  border-radius: 16rpx;
  z-index: 2;
}

.card-image {
  width: 200rpx;
  min-height: 240rpx;
  flex-shrink: 0;
}

.dog-photo {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.dog-photo-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #fef3c7, #fbbf24);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 72rpx;
}

.card-content {
  flex: 1;
  padding: 20rpx 24rpx 20rpx 24rpx;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
  justify-content: center;
}

.dog-name {
  display: block;
  font-size: 30rpx;
  font-weight: 600;
  color: #1f2937;
  padding-right: 130rpx;
  line-height: 1.35;
  white-space: normal;
  word-break: break-all;
}

.info-row {
  display: flex;
  gap: 12rpx;
  flex-wrap: wrap;
}

.info-tag {
  font-size: 22rpx;
  padding: 4rpx 16rpx;
  border-radius: 16rpx;
}

.info-tag.breed {
  background: #eff6ff;
  color: #3b82f6;
}

.info-tag.color {
  background: #f0fdf4;
  color: #16a34a;
}

.dog-address {
  display: block;
  font-size: 24rpx;
  color: #6b7280;
  line-height: 1.45;
  white-space: normal;
  word-break: break-all;
}

.bottom-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.dog-time {
  font-size: 22rpx;
  color: #9ca3af;
}

.card-arrow {
  position: absolute;
  right: 16rpx;
  top: 50%;
  transform: translateY(-50%);
  font-size: 40rpx;
  color: #cccccc;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 120rpx 0;
}

.empty-icon {
  font-size: 120rpx;
  margin-bottom: 24rpx;
}

.empty-text {
  font-size: 30rpx;
  color: #666666;
}

/* 加载中 */
.loading-state {
  display: flex;
  justify-content: center;
  padding: 60rpx 0;
}

.loading-text {
  font-size: 28rpx;
  color: #999999;
}

/* 分页 */
.pagination-footer {
  margin-top: 20rpx;
  padding-bottom: 40rpx;
}

.load-more {
  text-align: center;
  padding: 24rpx 0;
}

.load-more-text {
  font-size: 26rpx;
  color: #999999;
}

.load-more-btn .load-more-text {
  color: #3b82f6;
}

.no-more .load-more-text {
  color: #cccccc;
}
</style>
