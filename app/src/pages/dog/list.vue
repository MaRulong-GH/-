<template>
  <view class="page">
    <view class="header">
      <text class="header-title">我的宠物</text>
      <button class="add-btn" @click="goToAdd">+ 添加</button>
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

    <!-- 犬列表 -->
    <template v-if="petKind === 'dog'">
      <view class="dog-list" v-if="dogs.length > 0">
        <view
          class="dog-card"
          v-for="dog in dogs"
          :key="dog.id"
          @click="viewDogDetail(dog)"
        >
          <view class="card-images">
            <swiper
              v-if="getDogImages(dog).length > 1"
              :key="'dog-swiper-' + dog.id + '-' + getDogImages(dog).length"
              class="dog-swiper"
              :indicator-dots="true"
              :autoplay="false"
              :duration="300"
              indicator-color="rgba(255,255,255,0.4)"
              indicator-active-color="#ffffff"
              @click.stop
            >
              <swiper-item v-for="(img, idx) in getDogImages(dog)" :key="img + '-' + idx">
                <image
                  :src="getImageUrl(img)"
                  mode="aspectFill"
                  class="dog-photo-full"
                />
              </swiper-item>
            </swiper>
            <image
              v-else-if="getDogImages(dog).length === 1"
              :src="getImageUrl(getDogImages(dog)[0])"
              mode="aspectFill"
              class="dog-photo-full"
            />
            <view v-else class="dog-photo-placeholder-full">🐕</view>
            <view class="photo-count-tag" v-if="getDogImages(dog).length > 1">
              {{ getDogImages(dog).length }}张注册照
            </view>
          </view>

          <view class="card-content">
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
                  <text class="info-value">{{ genderText(dog.gender) }}</text>
                </view>
                <view class="info-item">
                  <text class="info-label">状态</text>
                  <text class="info-value status" :class="'status-' + (dog.status || 'ACTIVE')">
                    {{ statusText(dog.status) }}
                  </text>
                </view>
              </view>
            </view>
          </view>

          <view class="card-arrow">›</view>
        </view>
      </view>

      <view class="empty-state" v-else-if="!dogLoading">
        <view class="empty-icon">🐶</view>
        <text class="empty-text">还没有添加宠物犬</text>
        <button class="btn-primary empty-btn" @click="goToAdd">添加我的宠物</button>
      </view>

      <view class="loading-state" v-if="dogLoading && !dogs.length">
        <text class="loading-text">加载中...</text>
      </view>

      <view class="pagination-footer" v-if="dogs.length > 0">
        <view v-if="dogLoadingMore" class="load-more">
          <text class="load-more-text">加载中...</text>
        </view>
        <view v-else-if="dogHasMore" class="load-more load-more-btn" @click="loadMoreDogs">
          <text class="load-more-text">加载更多</text>
        </view>
        <view v-else-if="dogTotal > 0" class="load-more no-more">
          <text class="load-more-text">共 {{ dogTotal }} 只，没有更多了</text>
        </view>
      </view>
    </template>

    <!-- 猫列表 -->
    <template v-else>
      <view class="dog-list" v-if="cats.length > 0">
        <view
          class="dog-card"
          v-for="cat in cats"
          :key="cat.id"
          @click="viewCatDetail(cat)"
        >
          <view class="card-images">
            <swiper
              v-if="getCatImages(cat).length > 1"
              :key="'cat-swiper-' + cat.id + '-' + getCatImages(cat).length"
              class="dog-swiper"
              :indicator-dots="true"
              :autoplay="false"
              :duration="300"
              indicator-color="rgba(255,255,255,0.4)"
              indicator-active-color="#ffffff"
              @click.stop
            >
              <swiper-item v-for="(img, idx) in getCatImages(cat)" :key="img + '-' + idx">
                <image
                  :src="getImageUrl(img)"
                  mode="aspectFill"
                  class="dog-photo-full"
                />
              </swiper-item>
            </swiper>
            <image
              v-else-if="getCatImages(cat).length === 1"
              :src="getImageUrl(getCatImages(cat)[0])"
              mode="aspectFill"
              class="dog-photo-full"
            />
            <view v-else class="dog-photo-placeholder-full">🐱</view>
            <view class="photo-count-tag" v-if="getCatImages(cat).length > 1">
              {{ getCatImages(cat).length }}张注册照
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
                  <text class="info-label">猫咪名称</text>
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
                  <text class="info-value">{{ genderText(cat.gender) }}</text>
                </view>
                <view class="info-item">
                  <text class="info-label">状态</text>
                  <text class="info-value status" :class="'status-' + (cat.status || 'ACTIVE')">
                    {{ statusText(cat.status) }}
                  </text>
                </view>
              </view>
            </view>
          </view>

          <view class="card-arrow">›</view>
        </view>
      </view>

      <view class="empty-state" v-else-if="!catLoading">
        <view class="empty-icon">🐱</view>
        <text class="empty-text">还没有添加猫咪</text>
        <button class="btn-primary empty-btn" @click="goToAdd">添加我的猫咪</button>
      </view>

      <view class="loading-state" v-if="catLoading && !cats.length">
        <text class="loading-text">加载中...</text>
      </view>

      <view class="pagination-footer" v-if="cats.length > 0">
        <view v-if="catLoadingMore" class="load-more">
          <text class="load-more-text">加载中...</text>
        </view>
        <view v-else-if="catHasMore" class="load-more load-more-btn" @click="loadMoreCats">
          <text class="load-more-text">加载更多</text>
        </view>
        <view v-else-if="catTotal > 0" class="load-more no-more">
          <text class="load-more-text">共 {{ catTotal }} 只，没有更多了</text>
        </view>
      </view>
    </template>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { onShow, onReachBottom } from '@dcloudio/uni-app'
import { getMyDogs } from '../../api/dog'
import { getMyCats } from '../../api/cat'
import { getImageUrl } from '../../utils/request'
import { useUserStore } from '../../stores/user'

const STORAGE_PET_LIST_KIND = 'pet_list_default_kind'

const userStore = useUserStore()
type PetKind = 'dog' | 'cat'
const petKind = ref<PetKind>('dog')

interface Dog {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  status?: string
  imagePath?: string
  imagePaths?: string[]
}

interface Cat {
  id: number
  name: string
  breed?: string
  color?: string
  gender?: string
  status?: string
  imagePath?: string
  imagePaths?: string[]
}

const PAGE_SIZE = 10

const dogs = ref<Dog[]>([])
const dogLoading = ref(false)
const dogLoadingMore = ref(false)
const dogPage = ref(1)
const dogTotal = ref(0)
const dogHasMore = ref(true)

const cats = ref<Cat[]>([])
const catLoading = ref(false)
const catLoadingMore = ref(false)
const catPage = ref(1)
const catTotal = ref(0)
const catHasMore = ref(true)

const checkLogin = () => {
  if (!userStore.isLoggedIn) {
    uni.showModal({
      title: '提示',
      content: '请先登录后再查看宠物列表',
      confirmText: '去登录',
      cancelText: '取消',
      success: (res) => {
        if (res.confirm) {
          uni.navigateTo({ url: '/pages/login/login' })
        }
      }
    })
    return false
  }
  return true
}

const loadDogs = async () => {
  if (!userStore.isLoggedIn) {
    dogs.value = []
    dogLoading.value = false
    return
  }
  dogPage.value = 1
  dogHasMore.value = true
  dogLoading.value = true
  try {
    const res = await getMyDogs({ page: 1, size: PAGE_SIZE })
    const data = res.data
    if (data && typeof data === 'object' && Array.isArray(data.records)) {
      dogs.value = data.records
      dogTotal.value = data.total ?? 0
      dogHasMore.value = dogs.value.length < dogTotal.value
    } else {
      dogs.value = []
      dogTotal.value = 0
      dogHasMore.value = false
    }
  } catch (error) {
    console.error('加载犬只失败', error)
    if (error && typeof error === 'object' && 'code' in error && (error as any).code === 401) {
      dogs.value = []
    }
  } finally {
    dogLoading.value = false
  }
}

const loadMoreDogs = async () => {
  if (!userStore.isLoggedIn || !dogHasMore.value || dogLoadingMore.value) return
  dogLoadingMore.value = true
  try {
    const nextPage = dogPage.value + 1
    const res = await getMyDogs({ page: nextPage, size: PAGE_SIZE })
    const data = res.data
    if (data && typeof data === 'object' && Array.isArray(data.records)) {
      dogs.value = dogs.value.concat(data.records)
      dogTotal.value = data.total ?? dogTotal.value
      dogPage.value = nextPage
      dogHasMore.value = dogs.value.length < dogTotal.value
    } else {
      dogHasMore.value = false
    }
  } catch (error) {
    console.error('加载更多犬只失败', error)
  } finally {
    dogLoadingMore.value = false
  }
}

const loadCats = async () => {
  if (!userStore.isLoggedIn) {
    cats.value = []
    catLoading.value = false
    return
  }
  catPage.value = 1
  catHasMore.value = true
  catLoading.value = true
  try {
    const res = await getMyCats({ page: 1, size: PAGE_SIZE })
    const data = res.data
    if (data && typeof data === 'object' && Array.isArray(data.records)) {
      cats.value = data.records
      catTotal.value = data.total ?? 0
      catHasMore.value = cats.value.length < catTotal.value
    } else {
      cats.value = []
      catTotal.value = 0
      catHasMore.value = false
    }
  } catch (error) {
    console.error('加载猫咪失败', error)
    if (error && typeof error === 'object' && 'code' in error && (error as any).code === 401) {
      cats.value = []
    }
  } finally {
    catLoading.value = false
  }
}

const loadMoreCats = async () => {
  if (!userStore.isLoggedIn || !catHasMore.value || catLoadingMore.value) return
  catLoadingMore.value = true
  try {
    const nextPage = catPage.value + 1
    const res = await getMyCats({ page: nextPage, size: PAGE_SIZE })
    const data = res.data
    if (data && typeof data === 'object' && Array.isArray(data.records)) {
      cats.value = cats.value.concat(data.records)
      catTotal.value = data.total ?? catTotal.value
      catPage.value = nextPage
      catHasMore.value = cats.value.length < catTotal.value
    } else {
      catHasMore.value = false
    }
  } catch (error) {
    console.error('加载更多猫咪失败', error)
  } finally {
    catLoadingMore.value = false
  }
}

const setPetKind = (kind: PetKind) => {
  if (petKind.value === kind) return
  petKind.value = kind
  if (!userStore.isLoggedIn) return
  if (kind === 'dog') {
    loadDogs()
  } else {
    loadCats()
  }
}

const getDogImages = (dog: Dog): string[] => {
  if (dog.imagePaths && dog.imagePaths.length > 0) {
    return dog.imagePaths
  }
  if (dog.imagePath) {
    return [dog.imagePath]
  }
  return []
}

const getCatImages = (cat: Cat): string[] => {
  if (cat.imagePaths && cat.imagePaths.length > 0) {
    return cat.imagePaths
  }
  if (cat.imagePath) {
    return [cat.imagePath]
  }
  return []
}

const genderText = (gender?: string) => {
  const map: Record<string, string> = {
    MALE: '公',
    FEMALE: '母',
    UNKNOWN: '未知'
  }
  return map[gender || 'UNKNOWN'] || '未知'
}

const statusText = (status?: string) => {
  const map: Record<string, string> = {
    ACTIVE: '正常',
    LOST: '走失',
    FOUND: '已找回',
    STRAY: '流浪'
  }
  return map[status || 'ACTIVE'] || '正常'
}

const goToAdd = () => {
  if (!checkLogin()) return
  const q = petKind.value === 'cat' ? '?kind=cat' : ''
  uni.navigateTo({ url: `/pages/dog/add${q}` })
}

const viewDogDetail = (dog: Dog) => {
  const dogData = encodeURIComponent(JSON.stringify(dog))
  uni.navigateTo({ url: `/pages/dog/detail?id=${dog.id}&dogData=${dogData}` })
}

const viewCatDetail = (cat: Cat) => {
  const catData = encodeURIComponent(JSON.stringify(cat))
  uni.navigateTo({ url: `/pages/cat/edit?id=${cat.id}&catData=${catData}` })
}

const onDogInfoUpdated = () => {
  if (userStore.isLoggedIn) loadDogs()
}

const onCatInfoUpdated = () => {
  if (userStore.isLoggedIn) loadCats()
}

const applyPendingKindFromStorage = () => {
  try {
    const pending = uni.getStorageSync(STORAGE_PET_LIST_KIND) as PetKind | ''
    if (pending === 'cat' || pending === 'dog') {
      petKind.value = pending
      uni.removeStorageSync(STORAGE_PET_LIST_KIND)
    }
  } catch {
    // ignore
  }
}

onMounted(() => {
  uni.$on('dogInfoUpdated', onDogInfoUpdated)
  uni.$on('catInfoUpdated', onCatInfoUpdated)
})

onUnmounted(() => {
  uni.$off('dogInfoUpdated', onDogInfoUpdated)
  uni.$off('catInfoUpdated', onCatInfoUpdated)
})

onShow(() => {
  applyPendingKindFromStorage()
  if (!userStore.isLoggedIn) {
    dogs.value = []
    cats.value = []
    return
  }
  if (petKind.value === 'dog') {
    loadDogs()
  } else {
    loadCats()
  }
})

onReachBottom(() => {
  if (petKind.value === 'dog') {
    if (dogHasMore.value && !dogLoading.value && !dogLoadingMore.value) {
      loadMoreDogs()
    }
  } else if (catHasMore.value && !catLoading.value && !catLoadingMore.value) {
    loadMoreCats()
  }
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 30rpx;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20rpx;
}

.header-title {
  font-size: 36rpx;
  font-weight: bold;
  color: #333333;
}

.add-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #ffffff;
  font-size: 28rpx;
  font-weight: 500;
  padding: 0 36rpx;
  height: 64rpx;
  line-height: 64rpx;
  border-radius: 32rpx;
  border: none;
  box-shadow: 0 6rpx 16rpx rgba(59, 130, 246, 0.3);
  transition: all 0.3s ease;
}

.add-btn::after {
  border: none;
}

.add-btn:active {
  transform: scale(0.96);
  opacity: 0.9;
}

.kind-tabs {
  display: flex;
  background: #e5e7eb;
  border-radius: 16rpx;
  padding: 6rpx;
  margin-bottom: 28rpx;
}

.kind-tab {
  flex: 1;
  text-align: center;
  font-size: 28rpx;
  font-weight: 500;
  color: #6b7280;
  padding: 18rpx 0;
  border-radius: 12rpx;
  transition: background 0.2s, color 0.2s;
}

.kind-tab.active {
  background: #ffffff;
  color: #2563eb;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.06);
}

.dog-list {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

.dog-card {
  background: #ffffff;
  border-radius: 16rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.08);
  position: relative;
}

.card-images {
  width: 100%;
  height: 400rpx;
  position: relative;
}

.dog-swiper {
  width: 100%;
  height: 400rpx;
}

.dog-photo-full {
  width: 100%;
  height: 400rpx;
  object-fit: cover;
}

.dog-photo-placeholder-full {
  width: 100%;
  height: 400rpx;
  background: linear-gradient(135deg, #fef3c7, #fbbf24);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 96rpx;
}

.photo-count-tag {
  position: absolute;
  top: 16rpx;
  right: 16rpx;
  background: rgba(0, 0, 0, 0.5);
  color: #ffffff;
  font-size: 22rpx;
  padding: 6rpx 16rpx;
  border-radius: 16rpx;
  z-index: 2;
}

.card-content {
  padding: 24rpx;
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

.card-arrow {
  position: absolute;
  right: 16rpx;
  top: 50%;
  transform: translateY(-50%);
  font-size: 40rpx;
  color: #cccccc;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 140rpx 0;
  background: #ffffff;
  border-radius: 24rpx;
  margin-top: 40rpx;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.06);
}

.empty-icon {
  font-size: 140rpx;
  margin-bottom: 30rpx;
}

.empty-text {
  font-size: 32rpx;
  color: #666666;
  margin-bottom: 50rpx;
}

.empty-btn {
  width: 360rpx;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 32rpx;
  border-radius: 48rpx;
}

.loading-state {
  display: flex;
  justify-content: center;
  padding: 60rpx 0;
}

.loading-text {
  font-size: 28rpx;
  color: #999999;
}

.pagination-footer {
  margin-top: 32rpx;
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

.load-more-btn:active {
  opacity: 0.8;
}

.no-more .load-more-text {
  color: #cccccc;
}
</style>
