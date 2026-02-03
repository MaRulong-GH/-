<template>
  <div class="ai-test">
    <el-card>
      <template #header>
        <h3>AI服务测试</h3>
      </template>

      <el-alert
        title="测试说明"
        type="info"
        :closable="false"
        style="margin-bottom: 20px"
      >
        <p>上传图片测试AI服务的特征提取功能</p>
        <p>支持格式：JPG、PNG</p>
      </el-alert>

      <el-upload
        class="upload-demo"
        drag
        :auto-upload="false"
        :on-change="handleFileChange"
        :file-list="fileList"
        accept="image/*"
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

      <div style="margin-top: 20px; text-align: center">
        <el-button
          type="primary"
          size="large"
          @click="handleTest"
          :loading="testing"
          :disabled="!selectedFile"
        >
          开始测试
        </el-button>
      </div>

      <!-- 测试结果 -->
      <el-card v-if="testResult" style="margin-top: 20px">
        <template #header>
          <h4>测试结果</h4>
        </template>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="特征维度">
            {{ testResult.dimension }}
          </el-descriptions-item>
          <el-descriptions-item label="文件大小">
            {{ formatFileSize(testResult.file_size) }}
          </el-descriptions-item>
          <el-descriptions-item label="文件类型">
            {{ testResult.file_type }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag type="success">成功</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="特征向量示例" :span="2">
            <el-tag
              v-for="(val, index) in testResult.feature_sample"
              :key="index"
              style="margin-right: 5px"
            >
              {{ val.toFixed(4) }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { testExtractFeatures } from '@/api/ai'
import type { UploadFile, UploadFiles } from 'element-plus'

const fileList = ref<UploadFiles>([])
const selectedFile = ref<File | null>(null)
const testing = ref(false)
const testResult = ref<any>(null)

const handleFileChange = (file: UploadFile) => {
  selectedFile.value = file.raw as File
  testResult.value = null
}

const handleTest = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }

  testing.value = true
  try {
    const response = await testExtractFeatures(selectedFile.value)
    if (response.code === 200) {
      testResult.value = response.data
      ElMessage.success('特征提取成功')
    } else {
      ElMessage.error(response.message || '测试失败')
    }
  } catch (error: any) {
    ElMessage.error(error.message || '测试失败')
  } finally {
    testing.value = false
  }
}

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}
</script>

<style scoped>
.ai-test {
  padding: 20px;
}

.upload-demo {
  width: 100%;
}
</style>

