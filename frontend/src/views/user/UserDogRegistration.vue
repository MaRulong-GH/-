<template>
  <div class="user-dog-registration">
    <el-page-header @back="$router.push('/user/home')" title="返回">
      <template #content>
        <span class="page-header-title">犬只注册</span>
      </template>
    </el-page-header>

    <el-card style="margin-top: 20px">
      <el-alert
        title="注册说明"
        type="info"
        :closable="false"
        style="margin-bottom: 20px"
      >
        <p>请上传您的爱犬照片并填写相关信息，系统将自动提取特征并建立档案</p>
        <p>支持格式：JPG、PNG，文件大小不超过 10MB</p>
      </el-alert>

      <el-steps :active="currentStep" finish-status="success" style="margin-bottom: 30px">
        <el-step title="上传图片" />
        <el-step title="填写信息" />
        <el-step title="确认提交" />
      </el-steps>

      <!-- 步骤1: 上传图片 -->
      <div v-if="currentStep === 0" class="step-content">
        <el-upload
          class="upload-demo"
          drag
          :auto-upload="false"
          :on-change="handleFileChange"
          :on-remove="handleFileRemove"
          :file-list="fileList"
          accept="image/*"
          :limit="1"
        >
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">
            将图片拖到此处，或<em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              支持 jpg/png 格式，文件大小不超过 10MB
            </div>
          </template>
        </el-upload>

        <div v-if="previewImage" class="preview-container">
          <img :src="previewImage" alt="预览" class="preview-image" />
        </div>

        <div class="step-actions">
          <el-button @click="currentStep = 1" :disabled="!selectedFile" type="primary">
            下一步
          </el-button>
        </div>
      </div>

      <!-- 步骤2: 填写信息 -->
      <div v-if="currentStep === 1" class="step-content">
        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="100px"
        >
          <el-form-item label="犬只名称" prop="name">
            <el-input v-model="form.name" placeholder="请输入犬只名称" />
          </el-form-item>
          <el-form-item label="品种" prop="breed">
            <el-input v-model="form.breed" placeholder="请输入品种" />
          </el-form-item>
          <el-form-item label="毛色">
            <el-input v-model="form.color" placeholder="请输入毛色" />
          </el-form-item>
          <el-form-item label="性别">
            <el-radio-group v-model="form.gender">
              <el-radio label="MALE">公</el-radio>
              <el-radio label="FEMALE">母</el-radio>
              <el-radio label="UNKNOWN">未知</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="出生日期">
            <el-date-picker
              v-model="form.birthDate"
              type="date"
              placeholder="选择日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>
          <el-form-item label="描述">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="4"
              placeholder="请输入描述信息（如：特殊标记、性格特点等）"
            />
          </el-form-item>
        </el-form>

        <div class="step-actions">
          <el-button @click="currentStep = 0">上一步</el-button>
          <el-button type="primary" @click="handleNext">下一步</el-button>
        </div>
      </div>

      <!-- 步骤3: 确认提交 -->
      <div v-if="currentStep === 2" class="step-content">
        <el-descriptions title="注册信息确认" :column="2" border>
          <el-descriptions-item label="犬只名称">
            {{ form.name || '未填写' }}
          </el-descriptions-item>
          <el-descriptions-item label="品种">
            {{ form.breed || '未填写' }}
          </el-descriptions-item>
          <el-descriptions-item label="毛色">
            {{ form.color || '未填写' }}
          </el-descriptions-item>
          <el-descriptions-item label="性别">
            {{ getGenderText(form.gender) }}
          </el-descriptions-item>
          <el-descriptions-item label="出生日期">
            {{ form.birthDate || '未填写' }}
          </el-descriptions-item>
          <el-descriptions-item label="文件">
            {{ selectedFile?.name }}
          </el-descriptions-item>
          <el-descriptions-item label="描述" :span="2">
            {{ form.description || '未填写' }}
          </el-descriptions-item>
        </el-descriptions>

        <div v-if="previewImage" class="preview-container" style="margin-top: 20px">
          <img :src="previewImage" alt="预览" class="preview-image" />
        </div>

        <div class="step-actions">
          <el-button @click="currentStep = 1">上一步</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">
            提交注册
          </el-button>
        </div>
      </div>

      <!-- 注册结果 -->
      <el-card v-if="registrationResult" style="margin-top: 20px">
        <template #header>
          <h4>注册结果</h4>
        </template>
        <el-result
          icon="success"
          title="注册成功"
          sub-title="您的爱犬信息已成功注册到系统"
        >
          <template #extra>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="注册ID">
                {{ registrationResult.registrationId }}
              </el-descriptions-item>
              <el-descriptions-item label="犬只ID">
                {{ registrationResult.dogId }}
              </el-descriptions-item>
              <el-descriptions-item label="犬只名称">
                {{ registrationResult.dogName }}
              </el-descriptions-item>
              <el-descriptions-item label="处理时间">
                {{ registrationResult.processingTime }}ms
              </el-descriptions-item>
            </el-descriptions>
            <div style="margin-top: 20px">
              <el-button type="primary" @click="handleReset">继续注册</el-button>
              <el-button @click="$router.push('/user/home')">返回主页</el-button>
            </div>
          </template>
        </el-result>
      </el-card>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import type { FormInstance, FormRules, UploadFile, UploadFiles } from 'element-plus'
import { registerDogWithImage, type RegistrationResponse } from '@/api/registration'

const router = useRouter()
const currentStep = ref(0)
const fileList = ref<UploadFiles>([])
const selectedFile = ref<File | null>(null)
const previewImage = ref<string | null>(null)
const submitting = ref(false)
const registrationResult = ref<RegistrationResponse | null>(null)
const formRef = ref<FormInstance>()

const form = reactive({
  name: '',
  breed: '',
  color: '',
  gender: 'UNKNOWN',
  birthDate: '',
  description: ''
})

const rules: FormRules = {
  name: [
    { required: true, message: '请输入犬只名称', trigger: 'blur' }
  ],
  breed: [
    { required: true, message: '请输入品种', trigger: 'blur' }
  ]
}

const handleFileChange = (file: UploadFile) => {
  selectedFile.value = file.raw as File
  
  // 生成预览
  if (file.raw) {
    const reader = new FileReader()
    reader.onload = (e) => {
      previewImage.value = e.target?.result as string
    }
    reader.readAsDataURL(file.raw)
  }
}

const handleFileRemove = () => {
  selectedFile.value = null
  previewImage.value = null
}

const handleNext = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate((valid) => {
    if (valid) {
      currentStep.value = 2
    }
  })
}

const handleSubmit = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先上传图片')
    return
  }

  submitting.value = true
  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    formData.append('name', form.name)
    formData.append('breed', form.breed)
    formData.append('color', form.color || '')
    formData.append('gender', form.gender)
    formData.append('birthDate', form.birthDate || '')
    formData.append('description', form.description || '')
    formData.append('registrationType', 'IMAGE')

    const response = await registerDogWithImage(formData)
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

const handleReset = () => {
  currentStep.value = 0
  fileList.value = []
  selectedFile.value = null
  previewImage.value = null
  registrationResult.value = null
  form.name = ''
  form.breed = ''
  form.color = ''
  form.gender = 'UNKNOWN'
  form.birthDate = ''
  form.description = ''
  formRef.value?.clearValidate()
}

const getGenderText = (gender: string) => {
  const map: Record<string, string> = {
    MALE: '公',
    FEMALE: '母',
    UNKNOWN: '未知'
  }
  return map[gender] || '未知'
}
</script>

<style scoped>
.user-dog-registration {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header-title {
  font-size: 18px;
  font-weight: 500;
}

.step-content {
  min-height: 400px;
}

.upload-demo {
  width: 100%;
  margin-bottom: 20px;
}

.preview-container {
  text-align: center;
  margin: 20px 0;
}

.preview-image {
  max-width: 100%;
  max-height: 400px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.step-actions {
  margin-top: 30px;
  text-align: center;
}

.step-actions .el-button {
  margin: 0 10px;
}
</style>

