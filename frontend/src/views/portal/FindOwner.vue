<template>
  <div class="find-owner-page">
    <el-card class="find-owner-card">
      <template #header>
        <div class="card-header">
          <div>
            <h2>寻找主人</h2>
            <p class="subtitle">
              路人上传疑似走失狗狗的照片，系统自动匹配已注册犬只并展示主人联系方式
            </p>
          </div>
          <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
        </div>
      </template>

      <el-row :gutter="20">
        <!-- 左侧：上传与说明 -->
        <el-col :span="8" :xs="24">
          <el-alert
            title="使用说明"
            type="info"
            :closable="false"
            class="info-alert"
          >
            <p>1. 这是面向路人的开放入口，无需登录。</p>
            <p>2. 请上传清晰的狗狗正面照片，尽量包含头部与身体特征。</p>
            <p>3. 系统会计算相似度并列出可能的匹配结果。</p>
          </el-alert>

          <el-upload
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
              将狗狗照片拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持 jpg/png 格式，文件大小不超过 10MB
              </div>
            </template>
          </el-upload>

          <div v-if="previewImage" class="preview-container">
            <h4>待搜索图片预览</h4>
            <img :src="previewImage" alt="预览" class="preview-image" />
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

        <!-- 右侧：搜索结果 -->
        <el-col :span="16" :xs="24">
          <div class="results-header">
            <h3>搜索结果</h3>
            <span v-if="results.length">共 {{ results.length }} 条匹配记录</span>
          </div>

          <el-empty
            v-if="!results.length && !searching"
            description="暂未搜索到匹配结果，请上传图片并点击“开始搜索”"
          />

          <el-skeleton
            v-else-if="searching"
            :rows="4"
            animated
          />

          <el-timeline v-else>
            <el-timeline-item
              v-for="(item, index) in results"
              :key="index"
              :timestamp="formatSimilarity(item.similarity)"
              placement="top"
            >
              <el-card class="result-card">
                <el-row :gutter="20">
                  <el-col :span="8" :xs="24">
                    <div class="dog-image-container">
                      <div v-if="item.dogImagePath" class="dog-image-wrapper">
                        <!-- 这里使用相对路径，后端需要提供静态文件访问接口 -->
                        <img
                          :src="buildImageUrl(item.dogImagePath)"
                          alt="狗狗照片"
                          class="dog-image"
                        />
                      </div>
                      <div v-else class="dog-image-placeholder">
                        无图片
                      </div>
                    </div>
                  </el-col>
                  <el-col :span="16" :xs="24">
                    <el-descriptions title="犬只信息" :column="2" size="small" border>
                      <el-descriptions-item label="犬只ID">
                        {{ item.dogId || '-' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="犬只名称">
                        {{ item.dogName || '未填写' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="品种">
                        {{ item.breed || '未填写' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="毛色">
                        {{ item.color || '未填写' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="状态">
                        {{ item.status || '-' }}
                      </el-descriptions-item>
                    </el-descriptions>

                    <el-descriptions
                      title="主人信息"
                      :column="2"
                      size="small"
                      border
                      style="margin-top: 12px"
                    >
                      <el-descriptions-item label="主人昵称">
                        {{ item.ownerName || '未知' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="联系电话">
                        {{ item.ownerPhone || '未提供' }}
                      </el-descriptions-item>
                      <el-descriptions-item label="邮箱">
                        {{ item.ownerEmail || '未提供' }}
                      </el-descriptions-item>
                    </el-descriptions>
                  </el-col>
                </el-row>
              </el-card>
            </el-timeline-item>
          </el-timeline>

          <el-alert
            v-if="results.length"
            type="warning"
            show-icon
            :closable="false"
            style="margin-top: 16px"
          >
            <template #title>温馨提示</template>
            <p>以上结果为相似度匹配，仅供参考。联系主人时请注意自身安全，并尽量在公共场合会面。</p>
          </el-alert>
        </el-col>
      </el-row>
    </el-card>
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
    const response = await searchDogByImage(selectedFile.value)
    if (response.code === 200 && response.data) {
      results.value = response.data.results || []
      if (!results.value.length) {
        ElMessage.info('未找到匹配的犬只')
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

// 根据后端的静态资源映射规则构造图片 URL
// 后端应用的 context-path 为 /api/v1，静态资源映射为 /uploads/**
// 因此前端访问路径为 /api/v1/uploads/{filePath}
const buildImageUrl = (path?: string) => {
  if (!path) return ''
  const url = `/api/v1/uploads/${path}`
  console.log('构建图片URL:', url, '原始路径:', path)
  return url
}
</script>

<style scoped>
.find-owner-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.find-owner-card {
  min-height: 500px;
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

.info-alert {
  margin-bottom: 16px;
}

.upload-area {
  width: 100%;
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

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.result-card {
  width: 100%;
}

.dog-image-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 180px;
}

.dog-image-wrapper {
  max-width: 100%;
  max-height: 180px;
}

.dog-image {
  max-width: 100%;
  max-height: 180px;
  border-radius: 8px;
  object-fit: cover;
}

.dog-image-placeholder {
  width: 100%;
  height: 180px;
  border-radius: 8px;
  background-color: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #c0c4cc;
}

@media (max-width: 768px) {
  .find-owner-card {
    padding: 10px;
  }
}
</style>

