<template>
  <div class="user-search-page">
    <el-page-header @back="$router.push('/user/home')" title="返回">
      <template #content>
        <span class="page-header-title">搜索识别</span>
      </template>
    </el-page-header>

    <el-card style="margin-top: 20px">
      <template #header>
        <div class="header">
          <h3>上传图片搜索</h3>
        </div>
      </template>

      <el-upload
        class="upload-demo"
        drag
        :auto-upload="false"
        :show-file-list="false"
        accept="image/*"
        :on-change="handleFileChange"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          上传查询图片，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 jpg/png 格式，文件大小不超过 10MB
          </div>
        </template>
      </el-upload>

      <div v-if="previewImage" class="preview-container">
        <h4>预览</h4>
        <img :src="previewImage" class="preview-image" />
      </div>

      <div class="actions">
        <el-button type="primary" size="large" :disabled="!selectedFile" :loading="searching" @click="handleSearch">
          开始搜索
        </el-button>
      </div>

      <el-divider />

      <el-empty v-if="!results.length && !searching" description="暂无搜索结果" />
      <el-skeleton v-else-if="searching" :rows="4" animated />

      <div v-else class="results">
        <h3>匹配结果</h3>
        <el-row :gutter="20">
          <el-col :span="8" v-for="(item, index) in results" :key="index">
            <el-card>
              <div class="result-media" @click="openDetail(item)">
                <el-image
                  v-if="item.dogImagePath"
                  :src="buildImageUrl(item.dogImagePath)"
                  class="result-image"
                  fit="cover"
                  :preview-src-list="[buildImageUrl(item.dogImagePath)]"
                  preview-teleported
                />
                <div v-else class="result-image-placeholder">无图片</div>

                <div class="result-overlay">
                  <div class="overlay-title">
                    <span class="overlay-name">{{ item.dogName || '未知犬只' }}</span>
                    <span class="overlay-sim">相似度 {{ (item.similarity * 100).toFixed(2) }}%</span>
                  </div>
                  <div class="overlay-desc">
                    <div>品种：{{ item.breed || '-' }}</div>
                    <div>毛色：{{ item.color || '-' }}</div>
                    <div>主人：{{ item.ownerName || '-' }}（{{ item.ownerPhone || '未提供' }}）</div>
                  </div>
                  <div class="overlay-tip">点击查看大图与详情</div>
                </div>
              </div>
              <p class="p-line"><b>相似度</b>：{{ (item.similarity * 100).toFixed(2) }}%</p>
              <p class="p-line"><b>犬只</b>：{{ item.dogName || '-' }}（{{ item.breed || '-' }}）</p>
              <p class="p-line"><b>主人</b>：{{ item.ownerName || '-' }} / {{ item.ownerPhone || '未提供' }}</p>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </el-card>

    <el-dialog v-model="detailVisible" title="匹配详情" width="720px">
      <div v-if="currentDetail" class="detail-content">
        <el-row :gutter="16">
          <el-col :span="10" :xs="24">
            <el-image
              v-if="currentDetail.dogImagePath"
              :src="buildImageUrl(currentDetail.dogImagePath)"
              fit="cover"
              class="detail-image"
              :preview-src-list="[buildImageUrl(currentDetail.dogImagePath)]"
              preview-teleported
            />
            <div v-else class="detail-image-placeholder">无图片</div>
          </el-col>
          <el-col :span="14" :xs="24">
            <el-descriptions :column="2" border size="small" title="犬只信息">
              <el-descriptions-item label="犬只ID">{{ currentDetail.dogId }}</el-descriptions-item>
              <el-descriptions-item label="相似度">
                {{ (currentDetail.similarity * 100).toFixed(2) }}%
              </el-descriptions-item>
              <el-descriptions-item label="名称">{{ currentDetail.dogName || '-' }}</el-descriptions-item>
              <el-descriptions-item label="品种">{{ currentDetail.breed || '-' }}</el-descriptions-item>
              <el-descriptions-item label="毛色">{{ currentDetail.color || '-' }}</el-descriptions-item>
              <el-descriptions-item label="状态">{{ currentDetail.status || '-' }}</el-descriptions-item>
            </el-descriptions>

            <el-descriptions :column="2" border size="small" title="主人信息" style="margin-top: 12px">
              <el-descriptions-item label="昵称">{{ currentDetail.ownerName || '-' }}</el-descriptions-item>
              <el-descriptions-item label="联系电话">{{ currentDetail.ownerPhone || '未提供' }}</el-descriptions-item>
              <el-descriptions-item label="邮箱" :span="2">{{ currentDetail.ownerEmail || '未提供' }}</el-descriptions-item>
            </el-descriptions>
          </el-col>
        </el-row>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { searchDogByImage, type FindOwnerResult } from '@/api/search'

const selectedFile = ref<File | null>(null)
const previewImage = ref<string | null>(null)
const searching = ref(false)
const results = ref<FindOwnerResult[]>([])
const detailVisible = ref(false)
const currentDetail = ref<FindOwnerResult | null>(null)

const validateFile = (file: File) => {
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
  if (!validateFile(raw)) return
  selectedFile.value = raw
  results.value = []

  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target?.result as string
  }
  reader.readAsDataURL(raw)
}

const handleSearch = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择图片')
    return
  }

  searching.value = true
  try {
    const res = await searchDogByImage(selectedFile.value)
    if (res.code === 200 && res.data) {
      results.value = res.data.results || []
      if (!results.value.length) {
        ElMessage.info('未找到匹配结果')
      } else {
        ElMessage.success(`找到 ${results.value.length} 条匹配结果`)
      }
    } else {
      ElMessage.error(res.message || '搜索失败')
    }
  } catch (e: any) {
    ElMessage.error(e.message || '搜索失败')
  } finally {
    searching.value = false
  }
}

const buildImageUrl = (path?: string) => {
  if (!path) return ''
  return `/api/v1/uploads/${path}`
}

const openDetail = (item: FindOwnerResult) => {
  currentDetail.value = item
  detailVisible.value = true
}
</script>

<style scoped>
.user-search-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.upload-demo {
  width: 100%;
}

.results {
  margin-top: 20px;
}

.page-header-title {
  font-size: 18px;
  font-weight: 500;
}

.preview-container {
  margin-top: 16px;
  text-align: center;
}

.preview-image {
  max-width: 100%;
  max-height: 260px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.actions {
  margin-top: 16px;
  text-align: center;
}

.result-image {
  width: 100%;
  height: 180px;
  object-fit: cover;
  border-radius: 8px;
}

.result-media {
  position: relative;
  cursor: pointer;
  border-radius: 8px;
  overflow: hidden;
}

.result-media :deep(.el-image__inner) {
  transition: transform 220ms ease, filter 220ms ease;
}

.result-media:hover :deep(.el-image__inner) {
  transform: scale(1.08);
  filter: saturate(1.05);
}

.result-overlay {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 10px 10px 8px;
  background: linear-gradient(180deg, rgba(0, 0, 0, 0.06), rgba(0, 0, 0, 0.72));
  color: #fff;
  opacity: 0;
  transform: translateY(8px);
  transition: opacity 220ms ease, transform 220ms ease;
}

.result-media:hover .result-overlay {
  opacity: 1;
  transform: translateY(0);
}

.overlay-title {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: baseline;
  font-weight: 600;
  line-height: 1.2;
}

.overlay-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.overlay-sim {
  font-size: 12px;
  opacity: 0.95;
  white-space: nowrap;
}

.overlay-desc {
  margin-top: 6px;
  font-size: 12px;
  opacity: 0.95;
  line-height: 1.4;
}

.overlay-tip {
  margin-top: 6px;
  font-size: 12px;
  opacity: 0.9;
}

.result-image-placeholder {
  width: 100%;
  height: 180px;
  border-radius: 8px;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #c0c4cc;
}

.p-line {
  margin: 8px 0 0;
}

.detail-image {
  width: 100%;
  height: 360px;
  border-radius: 10px;
}

.detail-image-placeholder {
  width: 100%;
  height: 360px;
  border-radius: 10px;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #c0c4cc;
}
</style>

