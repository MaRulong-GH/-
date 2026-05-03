<template>
  <view class="page-wrap">
    <view class="custom-navbar" :style="{ paddingTop: statusBarPx + 'px' }">
      <view class="navbar-inner">
        <view class="nav-back" @click="goBack">
          <text class="nav-back-icon">‹</text>
        </view>
        <text class="nav-title">添加宠物</text>
      </view>
    </view>
    <view class="page" @click="onPageClick">
    <view class="form-card">
      <view class="kind-tabs">
        <view class="kind-tab" :class="{ active: petKind === 'dog' }" @click="setPetKind('dog')">狗狗</view>
        <view class="kind-tab" :class="{ active: petKind === 'cat' }" @click="setPetKind('cat')">猫猫</view>
      </view>

      <view class="input-group">
        <text class="input-label">{{ nameLabel }} <text class="required">*</text></text>
        <input
          class="input-field"
          type="text"
          v-model="form.name"
          :placeholder="namePlaceholder"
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
          <view v-if="form.breed && !showBreedDropdown" class="breed-selected-tag" @click="clearBreed">
            <text class="breed-tag-text">{{ form.breed }}</text>
            <text class="breed-tag-clear">✕</text>
          </view>
        </view>
        <!-- 品种下拉列表 -->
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
        <text class="input-label">宠物状态</text>
        <view class="status-options">
          <view
            class="status-option"
            :class="{ active: form.status === 'ACTIVE' }"
            @click="form.status = 'ACTIVE'"
          >
            <text class="status-text">在家</text>
          </view>
          <view
            class="status-option"
            :class="{ active: form.status === 'LOST' }"
            @click="form.status = 'LOST'"
          >
            <text class="status-text">走失</text>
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
          :placeholder="descPlaceholder"
          :maxlength="500"
        />
      </view>

      <!-- 位置信息 -->
      <view class="input-group">
        <text class="input-label">位置信息（选填）</text>
        <view class="location-row">
          <button class="locate-btn" @click="getCurrentLocation" :loading="locating">
            📍 自动定位
          </button>
          <button class="locate-btn secondary" @click="openMapPicker">
            🗺️ 地图选点
          </button>
        </view>
        <view class="location-info" v-if="form.address || (form.latitude && form.longitude)">
          <text class="location-address">{{ form.address || '未解析到详细地址' }}</text>
          <text class="location-coord">经度：{{ form.longitude }}</text>
          <text class="location-coord">纬度：{{ form.latitude }}</text>
        </view>
        <view class="location-placeholder" v-else>
          <text class="location-hint">未设置位置信息，可点击“自动定位”获取</text>
        </view>
      </view>
    </view>

    <button class="btn-primary submit-btn" @click="handleSubmit">
      下一步：上传照片
    </button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, reactive, ref, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { get } from '../../utils/request'
import { searchDogBreeds, type DogBreed } from '../../api/dogBreed'
import { searchCatBreeds, type CatBreed } from '../../api/catBreed'

type PetKind = 'dog' | 'cat'

const petKind = ref<PetKind>('dog')

const nameLabel = computed(() => (petKind.value === 'cat' ? '猫咪名称' : '宠物名称'))
const namePlaceholder = computed(() =>
  petKind.value === 'cat' ? '请输入猫咪名称' : '请输入宠物名称'
)
const descPlaceholder = computed(() =>
  petKind.value === 'cat' ? '描述猫咪的特征、性格等' : '描述宠物的特征、性格等'
)

const locating = ref(false)
const statusBarPx = ref(0)

const goBack = () => {
  uni.navigateBack({
    fail: () => {
      uni.switchTab({ url: '/pages/user/profile' })
    }
  })
}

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

// ========== 品种搜索下拉 ==========
const breedKeyword = ref('')
const breedOptions = ref<(DogBreed | CatBreed)[]>([])
const showBreedDropdown = ref(false)
const breedLoading = ref(false)
let breedTimer: ReturnType<typeof setTimeout> | null = null

const fetchBreeds = async (keyword: string) => {
  breedLoading.value = true
  try {
    const res =
      petKind.value === 'cat'
        ? await searchCatBreeds(keyword)
        : await searchDogBreeds(keyword)
    breedOptions.value = res.data || []
  } catch {
    breedOptions.value = []
  } finally {
    breedLoading.value = false
  }
}

const setPetKind = (k: PetKind) => {
  if (petKind.value === k) return
  petKind.value = k
  showBreedDropdown.value = false
  form.breed = ''
  breedKeyword.value = ''
  breedOptions.value = []
  fetchBreeds('')
}

onLoad((query: Record<string, string | undefined>) => {
  const kind = (query?.kind != null ? String(query.kind) : '').toLowerCase()
  if (kind === 'cat') {
    petKind.value = 'cat'
  }
})

const onBreedInput = () => {
  if (breedTimer) clearTimeout(breedTimer)
  showBreedDropdown.value = true
  breedTimer = setTimeout(() => {
    fetchBreeds(breedKeyword.value.trim())
  }, 300)
}

const selectBreed = (item: DogBreed | CatBreed) => {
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
  try {
    statusBarPx.value = uni.getSystemInfoSync().statusBarHeight || 0
  } catch {
    statusBarPx.value = 0
  }
  fetchBreeds('')
})

// 日期选择
const onDateChange = (e: any) => {
  form.birthDate = e.detail.value
}

// 自动定位（与用户注册一致：先取经纬度，再走后端 /geocode/reverse 解析详细地址）
const getCurrentLocation = () => {
  locating.value = true
  uni.getLocation({
    type: 'gcj02',
    success: (pos) => {
      reverseGeocode(pos.latitude, pos.longitude)
    },
    fail: () => {
      locating.value = false
      uni.showToast({ title: '定位失败，请检查定位权限', icon: 'none' })
    }
  })
}

const reverseGeocode = async (lat: number, lng: number) => {
  try {
    const res: any = await get('/geocode/reverse', { lat, lng }, { showLoading: false })
    locating.value = false
    form.latitude = lat
    form.longitude = lng

    if (res.data) {
      const r = res.data
      form.address = r.address || r.formatted_addresses?.recommend || ''
    } else {
      form.address = ''
    }
    uni.showToast({ title: '定位成功', icon: 'success' })
  } catch (e) {
    locating.value = false
    form.latitude = lat
    form.longitude = lng
    form.address = ''
    uni.showToast({ title: '定位成功，地址解析失败', icon: 'none' })
  }
}

// 地图选点（与注册页一致）- 用户手动在地图上选择位置
const openMapPicker = () => {
  uni.chooseLocation({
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
        // 拿到经纬度后，再调逆地理编码获取更精确的行政区详情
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

const goAddCat = () => {
  uni.redirectTo({ url: '/pages/cat/add' })
}

// 下一步：跳转到注册页面，携带表单数据
const handleSubmit = () => {
  if (!form.name.trim()) {
    uni.showToast({
      title: petKind.value === 'cat' ? '请输入猫咪名称' : '请输入宠物名称',
      icon: 'none'
    })
    return
  }

  // 将表单数据编码后传递到注册页面
  const formData = encodeURIComponent(JSON.stringify({
    name: form.name.trim(),
    breed: form.breed || '',
    color: form.color || '',
    gender: form.gender,
    status: form.status,
    birthDate: form.birthDate || '',
    description: form.description || '',
    latitude: form.latitude,
    longitude: form.longitude,
    address: form.address
  }))

  const regPath = petKind.value === 'cat' ? '/pages/cat/register' : '/pages/dog/register'
  uni.navigateTo({
    url: `${regPath}?formData=${formData}`
  })
}
</script>

<style scoped>
.page-wrap {
  min-height: 100vh;
  background: #f5f5f5;
}

.custom-navbar {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  flex-shrink: 0;
}

.navbar-inner {
  height: 88rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  padding: 0 24rpx;
}

.nav-back {
  position: absolute;
  left: 4rpx;
  top: 0;
  bottom: 0;
  width: 88rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-back-icon {
  color: #ffffff;
  font-size: 56rpx;
  line-height: 1;
  font-weight: 300;
}

.nav-title {
  color: #ffffff;
  font-size: 34rpx;
  font-weight: 600;
}

.page {
  padding: 30rpx;
}

.form-card {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 30rpx;
  margin-bottom: 30rpx;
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
  transition:
    background-color 0.2s ease,
    color 0.2s ease,
    box-shadow 0.2s ease;
}

.kind-tab.active {
  background: #ffffff;
  color: #2563eb;
  box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.06);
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

.submit-btn {
  width: 100%;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 34rpx;
  font-weight: 600;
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
}

.locate-btn.secondary {
  background: #f3f4f6;
  color: #374151;
}

.location-info {
  margin-top: 16rpx;
}

.location-address {
  display: block;
  font-size: 26rpx;
  color: #333333;
  margin-bottom: 4rpx;
}

.location-coord {
  display: block;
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

/* 品种选择器 */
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
</style>
