<template>
  <div :class="['user-cat-registration', { 'admin-page-shell page-shell': isAdmin }]">
    <el-page-header @back="router.push(backPath)" :title="backTitle">
      <template #content>
        <span class="page-header-title">猫只注册</span>
      </template>
    </el-page-header>

    <el-card style="margin-top: 20px">
      <div class="header-banner">
        <div class="banner-title">为 {{ form.name || '爱猫' }} 注册识别特征</div>
        <div class="banner-desc">请先填写基本信息，再上传正面照与侧面照（必填），面部特写可选</div>
      </div>

      <el-steps :active="currentStep" finish-status="success" style="margin-bottom: 30px">
        <el-step title="填写信息" />
        <el-step title="上传照片" />
        <el-step title="确认提交" />
      </el-steps>

      <!-- 步骤1: 填写信息 -->
      <div v-if="currentStep === 0" class="step-content">
        <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
          <el-form-item label="猫只名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入猫只名称" />
          </el-form-item>
          <el-form-item label="品种" prop="breed">
            <el-select
              v-model="form.breed"
              filterable
              remote
              reserve-keyword
              allow-create
              default-first-option
              placeholder="输入关键词搜索品种"
              :remote-method="searchBreed"
              :loading="breedLoading"
              style="width: 100%"
              @change="onBreedChange"
            >
              <el-option
                v-for="item in breedOptions"
                :key="item.name"
                :label="item.name"
                :value="item.name"
              >
                <span>{{ item.name }}</span>
                <span v-if="item.description" style="float: right; color: #909399; font-size: 12px; max-width: 160px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{{ item.description }}</span>
              </el-option>
            </el-select>
          </el-form-item>
          <el-form-item label="毛色">
            <el-input v-model="form.color" placeholder="如：橘色、三花" />
          </el-form-item>
          <el-form-item label="性别">
            <el-radio-group v-model="form.gender">
              <el-radio label="MALE">公</el-radio>
              <el-radio label="FEMALE">母</el-radio>
              <el-radio label="UNKNOWN">未知</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="状态">
            <el-radio-group v-model="form.status">
              <el-radio label="ACTIVE">
                <el-tag type="success" size="small" effect="plain">在家</el-tag>
              </el-radio>
              <el-radio label="LOST">
                <el-tag type="danger" size="small" effect="plain">走失</el-tag>
              </el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="出生日期">
            <el-date-picker
              v-model="form.birthDate"
              type="date"
              placeholder="选择日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item label="描述">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="3"
              placeholder="描述宠物的特征、性格等"
            />
          </el-form-item>
          <el-form-item label="位置信息">
            <div class="location-row">
              <el-button type="primary" :loading="locating" @click="getCurrentLocation">自动定位</el-button>
              <el-button @click="openMapPicker">地图选点</el-button>
            </div>
            <div v-if="form.address || (form.latitude != null && form.longitude != null)" class="location-info">
              <div class="location-address">{{ form.address || '未解析到详细地址' }}</div>
              <div class="location-coord">经度：{{ form.longitude }} 纬度：{{ form.latitude }}</div>
            </div>
            <div v-else class="location-hint">选填，可点击自动定位或地图选点</div>
          </el-form-item>
        </el-form>
        <div class="step-actions">
          <el-button type="primary" @click="goStep1">下一步：上传照片</el-button>
        </div>
      </div>

      <!-- 步骤2: 上传照片（正面、侧面、面部特写） -->
      <div v-if="currentStep === 1" class="step-content">
        <el-alert
          title="拍照建议"
          type="info"
          :closable="false"
          show-icon
          style="margin-bottom: 20px"
        >
          <template #default>
            <ul class="photo-tips">
              <li>光线充足、背景简洁，避免逆光与运动模糊</li>
              <li>正面照：面朝镜头，五官与耳朵清晰可见</li>
              <li>侧面照：展示完整体型轮廓</li>
              <li>面部特写（可选）：近距离拍摄面部花纹，可提升匹配精度</li>
            </ul>
          </template>
        </el-alert>

        <div class="photo-section">
          <div class="photo-item">
            <div class="photo-header">
              <span class="photo-title">正面照 <span class="required">*</span></span>
              <span class="photo-desc">面向镜头，确保五官清晰可见</span>
            </div>
            <el-upload
              class="photo-upload"
              drag
              :auto-upload="false"
              :show-file-list="false"
              accept="image/*"
              :limit="1"
              @change="(f: any) => setPhoto('front', f)"
            >
              <div v-if="!photos.front" class="upload-placeholder">
                <el-icon class="upload-icon"><Camera /></el-icon>
                <div>点击或拖拽上传正面照</div>
                <div class="upload-tip">支持 jpg/png，建议 224×224 以上</div>
              </div>
              <div v-else class="preview-wrap">
                <img :src="photos.front.preview" class="preview-img" alt="正面照" />
                <div class="preview-mask">
                  <el-button size="small" @click.stop="removePhoto('front')">重新上传</el-button>
                </div>
                <el-tag
                  v-if="photos.front.quality"
                  :type="qualityTagType(photos.front.quality)"
                  size="small"
                  class="quality-tag"
                >{{ qualityLabel(photos.front.quality) }}</el-tag>
              </div>
            </el-upload>
          </div>

          <div class="photo-item">
            <div class="photo-header">
              <span class="photo-title">侧面照 <span class="required">*</span></span>
              <span class="photo-desc">拍摄猫猫侧面，展示体型轮廓</span>
            </div>
            <el-upload
              class="photo-upload"
              drag
              :auto-upload="false"
              :show-file-list="false"
              accept="image/*"
              :limit="1"
              @change="(f: any) => setPhoto('side', f)"
            >
              <div v-if="!photos.side" class="upload-placeholder">
                <el-icon class="upload-icon"><Camera /></el-icon>
                <div>点击或拖拽上传侧面照</div>
                <div class="upload-tip">支持 jpg/png，建议 224×224 以上</div>
              </div>
              <div v-else class="preview-wrap">
                <img :src="photos.side.preview" class="preview-img" alt="侧面照" />
                <div class="preview-mask">
                  <el-button size="small" @click.stop="removePhoto('side')">重新上传</el-button>
                </div>
                <el-tag
                  v-if="photos.side.quality"
                  :type="qualityTagType(photos.side.quality)"
                  size="small"
                  class="quality-tag"
                >{{ qualityLabel(photos.side.quality) }}</el-tag>
              </div>
            </el-upload>
          </div>

          <div class="photo-item">
            <div class="photo-header">
              <span class="photo-title">面部特写 <el-tag size="small" type="info">选填</el-tag></span>
              <span class="photo-desc">近距离拍摄面部花纹，可显著提升匹配精度</span>
            </div>
            <el-upload
              class="photo-upload"
              drag
              :auto-upload="false"
              :show-file-list="false"
              accept="image/*"
              :limit="1"
              @change="(f: any) => setPhoto('nose', f)"
            >
              <div v-if="!photos.nose" class="upload-placeholder nose-optional">
                <el-icon class="upload-icon"><ZoomIn /></el-icon>
                <div>点击或拖拽上传面部特写</div>
                <div class="upload-tip">选填，建议面部占画面 50% 以上</div>
              </div>
              <div v-else class="preview-wrap">
                <img :src="photos.nose.preview" class="preview-img" alt="面部特写" />
                <div class="preview-mask">
                  <el-button size="small" @click.stop="removePhoto('nose')">删除</el-button>
                </div>
                <el-tag
                  v-if="photos.nose.quality"
                  :type="qualityTagType(photos.nose.quality)"
                  size="small"
                  class="quality-tag"
                >{{ qualityLabel(photos.nose.quality) }}</el-tag>
              </div>
            </el-upload>
          </div>
        </div>
        <div class="step-actions">
          <el-button @click="currentStep = 0">上一步</el-button>
          <el-button type="primary" @click="goStep2" :disabled="!canGoConfirm">下一步：确认提交</el-button>
        </div>
      </div>

      <!-- 步骤3: 确认提交 -->
      <div v-if="currentStep === 2" class="step-content">
        <el-descriptions title="注册信息确认" :column="2" border>
          <el-descriptions-item label="猫只名称">{{ form.name || '未填写' }}</el-descriptions-item>
          <el-descriptions-item label="品种">{{ form.breed || '未填写' }}</el-descriptions-item>
          <el-descriptions-item label="毛色">{{ form.color || '未填写' }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ getGenderText(form.gender) }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="form.status === 'LOST' ? 'danger' : 'success'" size="small">
              {{ form.status === 'LOST' ? '走失' : '在家' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="出生日期">{{ form.birthDate || '未填写' }}</el-descriptions-item>
          <el-descriptions-item label="位置">{{ form.address || '未填写' }}</el-descriptions-item>
          <el-descriptions-item label="正面照">{{ photos.front ? '已上传' : '未上传' }}</el-descriptions-item>
          <el-descriptions-item label="侧面照">{{ photos.side ? '已上传' : '未上传' }}</el-descriptions-item>
          <el-descriptions-item label="面部特写">{{ photos.nose ? '已上传' : '未填' }}</el-descriptions-item>
          <el-descriptions-item label="描述" :span="2">{{ form.description || '未填写' }}</el-descriptions-item>
        </el-descriptions>
        <div class="preview-row" v-if="photos.front || photos.side || photos.nose">
          <div v-if="photos.front" class="preview-card">
            <img :src="photos.front.preview" alt="正面" />
            <span>正面照</span>
          </div>
          <div v-if="photos.side" class="preview-card">
            <img :src="photos.side.preview" alt="侧面" />
            <span>侧面照</span>
          </div>
          <div v-if="photos.nose" class="preview-card">
            <img :src="photos.nose.preview" alt="面部特写" />
            <span>面部特写</span>
          </div>
        </div>
        <div class="step-actions">
          <el-button @click="currentStep = 1">上一步</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">提交注册</el-button>
        </div>
      </div>

      <!-- 注册结果 -->
      <el-card v-if="registrationResult" style="margin-top: 20px">
        <template #header><h4>注册结果</h4></template>
        <el-result icon="success" title="注册成功" sub-title="您的爱猫信息已成功注册到系统">
          <template #extra>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="注册ID">{{ registrationResult.registrationId }}</el-descriptions-item>
              <el-descriptions-item label="猫只ID">{{ registrationResult.catId }}</el-descriptions-item>
              <el-descriptions-item label="猫只名称">{{ registrationResult.catName }}</el-descriptions-item>
              <el-descriptions-item label="处理时间">{{ registrationResult.processingTime }}ms</el-descriptions-item>
            </el-descriptions>
            <div style="margin-top: 20px">
              <el-button type="primary" @click="handleReset">继续注册</el-button>
              <el-button @click="router.push(backPath)">{{ homeButtonText }}</el-button>
            </div>
          </template>
        </el-result>
      </el-card>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useRegistrationContext } from '@/composables/useRegistrationContext'
import { Camera, ZoomIn } from '@element-plus/icons-vue'
import type { FormInstance, FormRules, UploadFile } from 'element-plus'
import { registerCatWithMultiImages } from '@/api/registration'
import type { CatRegistrationResponse } from '@/api/cat'
import request from '@/api/request'

const router = useRouter()
const { isAdmin, backPath, backTitle, homeButtonText } = useRegistrationContext()

const currentStep = ref(0)
const formRef = ref<FormInstance>()
const locating = ref(false)
const submitting = ref(false)
const registrationResult = ref<CatRegistrationResponse | null>(null)

// --- 品种搜索 ---
const breedLoading = ref(false)
const breedOptions = ref<Array<{ name: string; description?: string }>>([])
const breedDescMap = ref<Record<string, string>>({})

async function searchBreed(query: string) {
  if (!query) {
    breedOptions.value = []
    return
  }
  breedLoading.value = true
  try {
    const res: any = await request.get('/cat-breeds/search', { params: { keyword: query, limit: 30 } })
    breedOptions.value = (res?.data || []).map((b: any) => {
      const name = b.name || String(b)
      const description = b.description || ''
      if (description) breedDescMap.value[name] = description
      return { name, description }
    })
  } catch {
    breedOptions.value = []
  } finally {
    breedLoading.value = false
  }
}

function onBreedChange(name: string) {
  if (!name) return
  const desc = breedDescMap.value[name]
  if (desc) {
    form.description = desc
  }
}

// --- 表单 ---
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

const rules: FormRules = {
  name: [{ required: true, message: '请输入猫只名称', trigger: 'blur' }],
  breed: [{ required: true, message: '请输入或选择品种', trigger: 'change' }]
}

// --- 照片与质量检测 ---
type QualityLevel = 'good' | 'ok' | 'bad'
type PhotoKey = 'front' | 'side' | 'nose'
interface PhotoItem {
  file: File
  preview: string
  quality?: QualityLevel
}
const photos = reactive<Record<PhotoKey, PhotoItem | null>>({
  front: null,
  side: null,
  nose: null
})

const canGoConfirm = computed(() => {
  if (!photos.front || !photos.side) return false
  if (photos.front.quality === 'bad' || photos.side.quality === 'bad') return false
  return true
})

function setPhoto(key: PhotoKey, uploadFile: UploadFile) {
  const raw = uploadFile.raw
  if (!raw) return
  if (raw.size > 10 * 1024 * 1024) {
    ElMessage.warning('图片大小不能超过 10MB')
    return
  }
  const preview = URL.createObjectURL(raw)
  photos[key] = { file: raw, preview }
  checkQuality(key, raw)
}

function removePhoto(key: PhotoKey) {
  if (photos[key]?.preview) URL.revokeObjectURL(photos[key]!.preview)
  photos[key] = null
}

function checkQuality(key: PhotoKey, file: File) {
  const img = new Image()
  img.onload = () => {
    const w = img.naturalWidth
    const h = img.naturalHeight
    const minDim = Math.min(w, h)
    let level: QualityLevel = 'good'
    if (minDim < 150) {
      level = 'bad'
    } else if (minDim < 224) {
      level = 'ok'
    }

    if (level === 'good' || level === 'ok') {
      const canvas = document.createElement('canvas')
      const ctx = canvas.getContext('2d')
      if (ctx) {
        const checkSize = 224
        canvas.width = checkSize
        canvas.height = checkSize
        ctx.drawImage(img, 0, 0, checkSize, checkSize)
        const imageData = ctx.getImageData(0, 0, checkSize, checkSize)
        const gray = new Float32Array(checkSize * checkSize)
        for (let i = 0; i < gray.length; i++) {
          const idx = i * 4
          gray[i] = 0.299 * imageData.data[idx] + 0.587 * imageData.data[idx + 1] + 0.114 * imageData.data[idx + 2]
        }
        let lapVar = 0
        let count = 0
        for (let y = 1; y < checkSize - 1; y++) {
          for (let x = 1; x < checkSize - 1; x++) {
            const idx = y * checkSize + x
            const lap = gray[idx - checkSize] + gray[idx + checkSize] + gray[idx - 1] + gray[idx + 1] - 4 * gray[idx]
            lapVar += lap * lap
            count++
          }
        }
        lapVar /= count
        if (lapVar < 30) {
          level = 'bad'
        } else if (lapVar < 80) {
          level = level === 'good' ? 'ok' : level
        }
      }
    }

    if (photos[key]) {
      photos[key]!.quality = level
    }
    if (level === 'bad') {
      ElMessage.warning(`${getPhotoName(key)}清晰度不足或分辨率过低，建议重新拍摄`)
    }
    URL.revokeObjectURL(img.src)
  }
  img.src = URL.createObjectURL(file)
}

function getPhotoName(key: PhotoKey) {
  const map: Record<PhotoKey, string> = { front: '正面照', side: '侧面照', nose: '面部特写' }
  return map[key]
}

function qualityTagType(q?: QualityLevel) {
  if (q === 'good') return 'success'
  if (q === 'ok') return 'warning'
  return 'danger'
}

function qualityLabel(q?: QualityLevel) {
  if (q === 'good') return '清晰'
  if (q === 'ok') return '一般'
  return '模糊'
}

// --- 步骤流转 ---
function goStep1() {
  formRef.value?.validate((valid) => {
    if (valid) currentStep.value = 1
  })
}

function goStep2() {
  if (!canGoConfirm.value) {
    if (photos.front?.quality === 'bad' || photos.side?.quality === 'bad') {
      ElMessage.warning('正面照或侧面照清晰度不足，请重新上传')
    } else {
      ElMessage.warning('请上传正面照和侧面照')
    }
    return
  }
  currentStep.value = 2
}

// --- 定位 ---
function getCurrentLocation() {
  locating.value = true
  if (!navigator.geolocation) {
    locating.value = false
    ElMessage.warning('浏览器不支持定位')
    return
  }
  navigator.geolocation.getCurrentPosition(
    async (pos) => {
      form.latitude = pos.coords.latitude
      form.longitude = pos.coords.longitude
      try {
        const res: any = await request.get('/geocode/reverse', {
          params: { lat: form.latitude, lng: form.longitude }
        })
        if (res?.data) {
          const r = res.data
          form.address = r.address || r.formatted_addresses?.recommend || ''
        }
      } catch {
        form.address = ''
      }
      locating.value = false
      ElMessage.success('定位成功')
    },
    () => {
      locating.value = false
      ElMessage.error('定位失败')
    },
    { enableHighAccuracy: true, timeout: 10000 }
  )
}

function openMapPicker() {
  ElMessage.info('请使用 App 或支持地图的浏览器进行选点')
}

// --- 提交 ---
async function handleSubmit() {
  if (!photos.front?.file || !photos.side?.file) {
    ElMessage.warning('请上传正面照和侧面照')
    return
  }
  const files: File[] = [photos.front.file, photos.side.file]
  const vectorTypes: string[] = ['FRONT', 'SIDE']
  if (photos.nose?.file) {
    files.push(photos.nose.file)
    vectorTypes.push('NOSE')
  }

  submitting.value = true
  try {
    const response: any = await registerCatWithMultiImages({
      name: form.name,
      breed: form.breed,
      color: form.color,
      gender: form.gender,
      status: form.status,
      birthDate: form.birthDate,
      description: form.description,
      latitude: form.latitude,
      longitude: form.longitude,
      address: form.address,
      files,
      vectorTypes
    })
    if (response.code === 200 && response.data) {
      registrationResult.value = response.data
      ElMessage.success('注册成功')
    } else {
      ElMessage.error(response.message || '注册失败')
    }
  } catch (error: any) {
    ElMessage.error(error.message || '注册失败')
  } finally {
    submitting.value = false
  }
}

function handleReset() {
  currentStep.value = 0
  registrationResult.value = null
  form.name = ''
  form.breed = ''
  form.color = ''
  form.gender = 'UNKNOWN'
  form.status = 'ACTIVE'
  form.birthDate = ''
  form.description = ''
  form.latitude = null
  form.longitude = null
  form.address = ''
  ;(['front', 'side', 'nose'] as PhotoKey[]).forEach((k) => {
    if (photos[k]?.preview) URL.revokeObjectURL(photos[k]!.preview)
    photos[k] = null
  })
  breedDescMap.value = {}
  formRef.value?.clearValidate()
}

function getGenderText(gender: string) {
  const map: Record<string, string> = { MALE: '公', FEMALE: '母', UNKNOWN: '未知' }
  return map[gender] || '未知'
}
</script>

<style scoped>
.user-cat-registration {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.user-cat-registration.admin-page-shell {
  height: 100%;
  min-height: 0;
  max-width: none;
  margin: 0;
  padding: 0;
  overflow-y: auto;
  box-sizing: border-box;
}

.page-header-title {
  font-size: 18px;
  font-weight: 500;
}

.header-banner {
  background: linear-gradient(135deg, #f59e0b, #d97706);
  color: #fff;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
}

.banner-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 8px;
}

.banner-desc {
  font-size: 14px;
  opacity: 0.9;
}

.step-content {
  min-height: 360px;
}

.location-row {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.location-info {
  margin-top: 12px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
}

.location-address {
  font-size: 14px;
  color: #333;
}

.location-coord {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
}

.location-hint {
  font-size: 12px;
  color: #999;
  margin-top: 8px;
}

.photo-tips {
  margin: 0;
  padding-left: 18px;
  line-height: 1.8;
  font-size: 13px;
}

.photo-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.photo-item {
  border: 1px solid #ebeef5;
  border-radius: 12px;
  padding: 16px;
  background: #fafafa;
}

.photo-header {
  margin-bottom: 12px;
}

.photo-title {
  font-weight: 600;
  font-size: 15px;
  color: #303133;
}

.photo-title .required {
  color: #f56c6c;
}

.photo-desc {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.photo-upload {
  width: 100%;
}

.photo-upload :deep(.el-upload-dragger) {
  width: 100%;
  padding: 24px;
}

.upload-placeholder {
  text-align: center;
  color: #606266;
  font-size: 14px;
}

.upload-placeholder.nose-optional {
  background: #fefce8;
}

.upload-icon {
  font-size: 48px;
  color: #c0c4cc;
  margin-bottom: 12px;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.preview-wrap {
  position: relative;
  display: inline-block;
}

.preview-img {
  max-width: 100%;
  max-height: 280px;
  display: block;
  border-radius: 8px;
}

.preview-mask {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  opacity: 0;
  transition: opacity 0.2s;
}

.preview-wrap:hover .preview-mask {
  opacity: 1;
}

.quality-tag {
  position: absolute;
  top: 8px;
  right: 8px;
}

.step-actions {
  margin-top: 30px;
  text-align: center;
}

.step-actions .el-button {
  margin: 0 10px;
}

.preview-row {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  margin-top: 20px;
}

.preview-card {
  width: 140px;
  text-align: center;
}

.preview-card img {
  width: 100%;
  height: 140px;
  object-fit: cover;
  border-radius: 8px;
}

.preview-card span {
  display: block;
  font-size: 12px;
  color: #606266;
  margin-top: 8px;
}
</style>
