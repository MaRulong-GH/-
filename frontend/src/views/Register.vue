<template>
  <div class="register-container">
    <el-card>
      <template #header>
        <h2>犬只注册</h2>
      </template>
      <el-tabs v-model="activeTab">
        <el-tab-pane label="图片注册" name="image">
          <el-upload
            class="upload-demo"
            drag
            :action="uploadUrl"
            :before-upload="beforeUpload"
            :on-success="handleSuccess"
            :on-error="handleError"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持 jpg/png 格式，文件大小不超过 10MB
              </div>
            </template>
          </el-upload>
        </el-tab-pane>
        <el-tab-pane label="视频注册" name="video">
          <el-upload
            class="upload-demo"
            drag
            :action="uploadUrl"
            :before-upload="beforeUpload"
            :on-success="handleSuccess"
            :on-error="handleError"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              将视频拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持 mp4/avi 格式，文件大小不超过 100MB，时长不超过 30 秒
              </div>
            </template>
          </el-upload>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'

const activeTab = ref('image')
const uploadUrl = ref('/api/v1/registration/dog/image')

const beforeUpload = (file: File) => {
  // TODO: 文件验证逻辑
  return true
}

const handleSuccess = (response: any) => {
  ElMessage.success('注册成功')
}

const handleError = (error: any) => {
  ElMessage.error('注册失败')
}
</script>

<style scoped>
.register-container {
  padding: 20px;
}

.upload-demo {
  width: 100%;
}
</style>

