<template>
  <div class="find-owner-page">
    <el-card class="find-owner-card">
      <template #header>
        <div class="card-header">
          <div>
            <h2>寻找主人</h2>
            <p class="subtitle">
              路人上传疑似走失宠物的照片，系统自动匹配已注册宠物并展示主人联系方式
            </p>
          </div>
          <el-button type="primary" @click="goBackHome">返回{{ backHomeLabel }}</el-button>
        </div>
      </template>

      <el-row :gutter="16" class="main-row">
        <!-- 左侧：类型选择 + 上传 + 说明 -->
        <el-col :span="5" :md="6" :sm="24" :xs="24" class="sidebar-col">
          <!-- 动物类型选择 -->
          <div class="pet-kind-section">
            <span class="pet-kind-label">宠物类型</span>
            <div class="pet-kind-row">
              <div
                class="pet-kind-chip"
                :class="{ active: petKind === 'dog' }"
                @click="switchKind('dog')"
              >
                <span class="pet-kind-icon">🐕</span>
                <span class="pet-kind-text">狗狗</span>
              </div>
              <div
                class="pet-kind-chip"
                :class="{ active: petKind === 'cat' }"
                @click="switchKind('cat')"
              >
                <span class="pet-kind-icon">🐈</span>
                <span class="pet-kind-text">猫咪</span>
              </div>
            </div>
          </div>

          <el-alert
            title="使用说明"
            type="info"
            :closable="false"
            class="info-alert"
          >
            <p>1. 选择宠物类型（狗狗或猫咪），无需登录。</p>
            <p>2. 上传清晰的宠物正面照片，尽量包含头部与身体特征。</p>
            <p>3. 系统会计算相似度并列出可能的匹配结果。</p>
          </el-alert>

          <el-upload
            v-if="!previewImage"
            class="upload-area"
            drag
            :auto-upload="false"
            :show-file-list="false"
            :before-upload="beforeUpload"
            :on-change="handleFileChange"
            accept="image/*"
          >
            <el-icon class="el-icon--upload">
              <upload-filled />
            </el-icon>
            <div class="el-upload__text">
              将{{ petKind === 'cat' ? '猫咪' : '狗狗' }}照片拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持 jpg/png 格式，文件大小不超过 10MB
              </div>
            </template>
          </el-upload>

          <div v-else class="preview-container">
            <div class="preview-header">
              <h4>待搜索图片预览</h4>
              <el-button type="primary" link @click="clearPreview">重新选择</el-button>
            </div>
            <img :src="previewImage" alt="预览" class="preview-image" />
            <p class="preview-tip">支持 jpg/png，不超过 10MB</p>
          </div>

          <div class="actions">
            <el-button
              type="primary"
              size="large"
              :disabled="!selectedFile"
              :loading="searching"
              @click="handleSearch"
            >
              开始搜索
            </el-button>
          </div>
        </el-col>

        <!-- 右侧：搜索结果（仅此区域滚动） -->
        <el-col :span="19" :md="18" :sm="24" :xs="24" class="results-col">
          <div class="results-panel">
            <div class="results-header">
              <h3>搜索结果</h3>
              <span v-if="results.length">共 {{ results.length }} 条匹配记录</span>
            </div>

            <div class="results-scroll">
              <el-empty
                v-if="!results.length && !searching"
                class="results-empty"
                description="暂未搜索到匹配结果，请上传图片并点击「开始搜索」"
              />

              <div v-else-if="searching" class="results-grid skeleton-grid">
                <el-skeleton v-for="i in 4" :key="i" animated>
                  <template #template>
                    <el-skeleton-item variant="image" style="width: 100%; height: 160px" />
                    <el-skeleton-item variant="h3" style="margin-top: 12px" />
                    <el-skeleton-item variant="text" style="margin-top: 8px" />
                  </template>
                </el-skeleton>
              </div>

              <template v-else>
                <div class="results-grid">
              <el-card
                v-for="(item, index) in results"
                :key="item.dogId ?? index"
                class="result-card"
                shadow="hover"
              >
                <div class="result-card-body">
                  <!-- 左侧：图片 -->
                  <div class="result-media">
                    <el-tag type="primary" effect="dark" size="small" class="similarity-tag">
                      {{ formatSimilarity(item.similarity) }}
                    </el-tag>
                    <template v-if="getPetImageUrls(item).length">
                      <span v-if="getPetImageUrls(item).length > 1" class="photo-count">
                        {{ getCarouselIndex(item.dogId) + 1 }}/{{ getPetImageUrls(item).length }}
                      </span>
                      <el-carousel
                        v-if="getPetImageUrls(item).length > 1"
                        :ref="(el) => setCarouselRef(item.dogId, el)"
                        height="270px"
                        :initial-index="getCarouselIndex(item.dogId)"
                        indicator-position="none"
                        arrow="hover"
                        :autoplay="false"
                        @change="(idx: number) => setCarouselIndex(item.dogId, idx)"
                      >
                        <el-carousel-item
                          v-for="(imgUrl, imgIdx) in getPetImageUrls(item)"
                          :key="imgIdx"
                        >
                          <el-image
                            :src="imgUrl"
                            fit="contain"
                            class="carousel-image"
                            :preview-src-list="getPetImageUrls(item)"
                            :initial-index="imgIdx"
                            preview-teleported
                          />
                        </el-carousel-item>
                      </el-carousel>
                      <div v-else class="single-image-wrap">
                        <el-image
                          :src="getPetImageUrls(item)[0]"
                          fit="contain"
                          class="carousel-image"
                          :preview-src-list="getPetImageUrls(item)"
                          preview-teleported
                        />
                      </div>
                      <div v-if="getPetImageUrls(item).length > 1" class="image-nav-btns">
                        <el-button size="small" link @click="carouselPrev(item.dogId)">上一张</el-button>
                        <el-button size="small" link type="primary" @click="carouselNext(item.dogId)">下一张</el-button>
                      </div>
                    </template>
                    <div v-else class="dog-image-placeholder">
                      无图片
                    </div>
                  </div>

                  <!-- 右侧：说明 -->
                  <div class="result-info">
                    <el-descriptions
                      :title="petKind === 'cat' ? '猫只信息' : '犬只信息'"
                      :column="1"
                      size="small"
                      border
                      class="result-desc"
                    >
                      <el-descriptions-item label="名称">
                        {{ item.dogName || '未填写' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="品种">
                        {{ item.breed || '未填写' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="毛色">
                        {{ item.color || '未填写' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="状态">
                        <el-tag v-if="item.status === 'LOST'" type="danger" size="small">走失</el-tag>
                        <el-tag v-else-if="item.status === 'ACTIVE'" type="success" size="small">在家</el-tag>
                        <span v-else>{{ item.status || '-' }}</span>
                      </el-descriptions-item>
                    </el-descriptions>

                    <el-descriptions
                      title="主人信息"
                      :column="1"
                      size="small"
                      border
                      class="result-desc result-desc-owner"
                    >
                      <el-descriptions-item label="昵称">
                        {{ item.ownerName || '未知' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="电话">
                        {{ item.ownerPhone || '未提供' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="邮箱">
                        <span class="email-text">{{ item.ownerEmail || '未提供' }}</span>
                      </el-descriptions-item>
                    </el-descriptions>
                  </div>
                </div>
              </el-card>
            </div>

                <el-alert
                  v-if="results.length"
                  type="warning"
                  show-icon
                  :closable="false"
                  class="results-tip"
                >
                  <template #title>温馨提示</template>
                  <p>以上结果为相似度匹配，仅供参考。联系主人时请注意自身安全，并尽量在公共场合会面。</p>
                </el-alert>
              </template>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, type ComponentPublicInstance } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import type { CarouselInstance } from 'element-plus'
import { searchDogByImage, searchCatByImage, type FindOwnerResult } from '@/api/search'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()
const backHomeLabel = computed(() => (userStore.isLoggedIn ? '用户中心' : '门户首页'))

function goBackHome() {
  router.push(userStore.isLoggedIn ? '/user/home' : '/')
}

const petKind = ref<'dog' | 'cat'>('dog')
const selectedFile = ref<File | null>(null)
const previewImage = ref<string | null>(null)
const searching = ref(false)
const results = ref<FindOwnerResult[]>([])

function switchKind(kind: 'dog' | 'cat') {
  if (petKind.value === kind) return
  petKind.value = kind
  clearPreview()
}

const beforeUpload = (file: File) => {
  const isImage = file.type.startsWith('image/')
  const isLt10M = file.size / 1024 / 1024 < 10
  if (!isImage) {
    ElMessage.error('只能上传图片文件')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB')
    return false
  }
  return true
}

const handleFileChange = (uploadFile: any) => {
  const raw = uploadFile.raw as File
  if (!beforeUpload(raw)) {
    return
  }
  selectedFile.value = raw
  results.value = []
  carouselIndexMap.value = {}
  carouselRefs.value = {}

  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target?.result as string
  }
  reader.readAsDataURL(raw)
}

const clearPreview = () => {
  selectedFile.value = null
  previewImage.value = null
  results.value = []
  carouselIndexMap.value = {}
  carouselRefs.value = {}
}

const handleSearch = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择图片')
    return
  }

  searching.value = true
  try {
    const searchFn = petKind.value === 'cat' ? searchCatByImage : searchDogByImage
    const response = await searchFn(selectedFile.value)
    if (response.code === 200 && response.data) {
      results.value = response.data.results || []
      if (!results.value.length) {
        ElMessage.info(`未找到匹配的${petKind.value === 'cat' ? '猫只' : '犬只'}`)
      } else {
        ElMessage.success(`找到 ${results.value.length} 条可能匹配的记录`)
      }
    } else {
      ElMessage.error(response.message || '搜索失败')
    }
  } catch (error: any) {
    ElMessage.error(error.message || '搜索失败')
  } finally {
    searching.value = false
  }
}

const formatSimilarity = (sim: number | undefined) => {
  if (sim === undefined || sim === null) return '相似度未知'
  return `相似度 ${(sim * 100).toFixed(2)}%`
}

const buildImageUrl = (path?: string) => {
  if (!path) return ''
  if (path.startsWith('http://') || path.startsWith('https://') || path.startsWith('data:') || path.startsWith('blob:')) return path
  return path.startsWith('/api/v1/') ? path : `/api/v1/${path.replace(/^\//, '')}`
}

/** 与 App 一致：优先 dogImagePaths，否则单张 dogImagePath */
const getPetImages = (item: FindOwnerResult): string[] => {
  if (item.dogImagePaths?.length) return item.dogImagePaths
  if (item.dogImagePath) return [item.dogImagePath]
  return []
}

const getPetImageUrls = (item: FindOwnerResult): string[] => {
  return getPetImages(item).map((p) => buildImageUrl(p)).filter(Boolean)
}

const carouselRefs = ref<Record<number, CarouselInstance>>({})
const carouselIndexMap = ref<Record<number, number>>({})

const setCarouselRef = (petId: number, el: Element | ComponentPublicInstance | null) => {
  if (el && 'setActiveItem' in (el as CarouselInstance)) {
    carouselRefs.value[petId] = el as CarouselInstance
  }
}

const getCarouselIndex = (petId: number) => carouselIndexMap.value[petId] ?? 0

const setCarouselIndex = (petId: number, idx: number) => {
  carouselIndexMap.value[petId] = idx
}

const carouselPrev = (petId: number) => {
  carouselRefs.value[petId]?.prev()
}

const carouselNext = (petId: number) => {
  carouselRefs.value[petId]?.next()
}
</script>

<style scoped>
.find-owner-page {
  box-sizing: border-box;
  width: 100%;
  height: 100vh;
  padding: 12px 16px 16px;
  margin: 0;
  background: #f0f2f5;
  overflow: hidden;
}

.find-owner-card {
  width: 100%;
  height: 100%;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.find-owner-card :deep(.el-card__header) {
  flex-shrink: 0;
}

.find-owner-card :deep(.el-card__body) {
  flex: 1;
  min-height: 0;
  overflow: hidden;
  padding: 16px 20px 20px;
  display: flex;
  flex-direction: column;
}

.main-row {
  flex: 1;
  min-height: 0;
  height: 100%;
  align-items: stretch;
}

.main-row > :deep(.el-col) {
  height: 100%;
}

.sidebar-col {
  overflow-y: auto;
  overflow-x: hidden;
}

.results-col {
  min-height: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.results-panel {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.results-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding-right: 6px;
}

.results-scroll::-webkit-scrollbar {
  width: 8px;
}

.results-scroll::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 4px;
}

.results-scroll::-webkit-scrollbar-track {
  background: #f0f2f5;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
}

.subtitle {
  margin: 4px 0 0;
  color: #909399;
  font-size: 13px;
}

.pet-kind-section {
  margin-bottom: 16px;
}

.pet-kind-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 10px;
}

.pet-kind-row {
  display: flex;
  gap: 12px;
}

.pet-kind-chip {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px 16px;
  border-radius: 10px;
  border: 2px solid #e4e7ed;
  background: #fafafa;
  cursor: pointer;
  transition: all 0.25s;
  user-select: none;
}

.pet-kind-chip:hover {
  border-color: #c0c4cc;
  background: #f5f7fa;
}

.pet-kind-chip.active {
  border-color: #409eff;
  background: #ecf5ff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.15);
}

.pet-kind-chip.active .pet-kind-text {
  color: #409eff;
  font-weight: 600;
}

.pet-kind-icon {
  font-size: 22px;
}

.pet-kind-text {
  font-size: 15px;
  color: #606266;
}

.info-alert {
  margin-bottom: 16px;
}

.upload-area {
  width: 100%;
}

.preview-container {
  margin-top: 0;
  text-align: center;
}

.preview-image {
  max-width: 100%;
  max-height: 260px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.preview-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.preview-header h4 {
  margin: 0;
  font-size: 15px;
  color: #303133;
}

.preview-tip {
  margin: 10px 0 0;
  font-size: 12px;
  color: #909399;
}

.actions {
  margin-top: 16px;
  text-align: center;
}

.results-header {
  flex-shrink: 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-right: 4px;
}

.results-header h3 {
  margin: 0;
}

.results-empty {
  padding: 48px 0;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  width: 100%;
}

.skeleton-grid .el-skeleton {
  padding: 16px;
  background: #fff;
  border-radius: 8px;
  border: 1px solid #ebeef5;
}

.result-card {
  width: 100%;
  overflow: visible;
}

.result-card :deep(.el-card__body) {
  padding: 12px;
}

.result-card-body {
  display: flex;
  flex-direction: row;
  gap: 12px;
  align-items: stretch;
  min-height: 0;
}

.result-media {
  position: relative;
  flex: 0 0 42%;
  max-width: 280px;
  min-width: 160px;
  min-height: 270px;
}

.result-info {
  flex: 1;
  min-width: 0;
  overflow: hidden;
}

.similarity-tag {
  position: absolute;
  top: 6px;
  left: 6px;
  z-index: 2;
  font-weight: 600;
}

.result-media .photo-count {
  position: absolute;
  top: 6px;
  right: 6px;
  z-index: 2;
  font-size: 11px;
  color: #fff;
  background: rgba(0, 0, 0, 0.45);
  padding: 2px 6px;
  border-radius: 4px;
}

.result-desc {
  margin-top: 0;
}

.result-desc-owner {
  margin-top: 8px;
}

.result-desc :deep(.el-descriptions__title) {
  font-size: 12px;
  margin-bottom: 4px;
}

.result-desc :deep(.el-descriptions__label) {
  width: 52px;
}

.result-desc :deep(.el-descriptions__content) {
  word-break: break-all;
}

.email-text {
  font-size: 12px;
  line-height: 1.4;
}

.results-tip {
  margin-top: 16px;
  grid-column: 1 / -1;
}

.result-media :deep(.el-carousel) {
  border-radius: 8px;
  overflow: hidden;
}

.result-media :deep(.el-carousel__item) {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}

.carousel-image {
  width: 100%;
  height: 270px;
  cursor: zoom-in;
  border-radius: 8px;
  background: #f5f7fa;
}

.carousel-image :deep(.el-image) {
  width: 100%;
  height: 270px;
  display: block;
}

.carousel-image :deep(.el-image__inner),
.carousel-image :deep(img) {
  width: 100%;
  height: 270px;
  object-fit: contain;
  object-position: center;
}

.result-media :deep(.el-carousel__container) {
  height: 270px;
}

.single-image-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  overflow: hidden;
  background: #f5f7fa;
  height: 270px;
}

.single-image-wrap .carousel-image {
  display: block;
  width: 100%;
  height: 100%;
}

.image-nav-btns {
  display: flex;
  justify-content: center;
  gap: 4px;
  margin-top: 4px;
}

.dog-image-placeholder {
  width: 100%;
  height: 270px;
  border-radius: 8px;
  background-color: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #c0c4cc;
}

@media (max-width: 768px) {
  .find-owner-page {
    padding: 8px;
    height: auto;
    min-height: 100vh;
    overflow: auto;
  }

  .find-owner-card {
    height: auto;
    overflow: visible;
  }

  .find-owner-card :deep(.el-card__body) {
    overflow: visible;
  }

  .main-row {
    height: auto;
  }

  .results-scroll {
    overflow: visible;
    max-height: none;
  }

  .results-grid {
    grid-template-columns: 1fr;
  }

  .result-card-body {
    flex-direction: column;
  }

  .result-media {
    flex: none;
    max-width: none;
    width: 100%;
  }
}
</style>
