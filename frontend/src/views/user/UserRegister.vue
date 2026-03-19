<template>
  <div class="user-register-container">
    <el-card class="register-card">
      <template #header>
        <div class="card-header">
          <h2>用户注册</h2>
          <p>创建您的账号，开始使用宠物识别服务</p>
        </div>
      </template>
      <el-form
        :model="form"
        :rules="rules"
        ref="formRef"
        label-width="0"
        size="large"
      >
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入用户名（英文/数字/下划线，3-20位）"
            prefix-icon="User"
            clearable
            @input="onUsernameInput"
          />
        </el-form-item>
        <el-form-item prop="nickname">
          <el-input
            v-model="form.nickname"
            placeholder="请输入昵称（选填，用于展示）"
            prefix-icon="User"
            clearable
          />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码（至少6位）"
            prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        <el-form-item prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
            type="password"
            placeholder="请确认密码"
            prefix-icon="Lock"
            show-password
          />
        </el-form-item>
        <el-form-item prop="email">
          <el-input
            v-model="form.email"
            placeholder="请输入邮箱（可选）"
            prefix-icon="Message"
            clearable
          />
        </el-form-item>
        <el-form-item prop="phone">
          <el-input
            v-model="form.phone"
            placeholder="请输入手机号（必填）"
            prefix-icon="Phone"
            clearable
          />
        </el-form-item>

        <!-- 位置信息 -->
        <el-form-item prop="address">
          <div class="location-section">
            <div class="location-header">
              <el-icon><Location /></el-icon>
              <span>位置信息</span>
            </div>
            <div class="location-input-row">
              <el-input
                v-model="form.address"
                placeholder="点击右侧按钮获取当前位置"
                prefix-icon="Location"
                clearable
                @clear="clearLocation"
              />
              <el-button
                type="primary"
                :icon="Aim"
                :loading="locating"
                @click="getCurrentLocation"
                class="locate-btn"
              >
                定位
              </el-button>
            </div>
            <div v-if="form.latitude && form.longitude" class="location-coords">
              <el-tag type="info" size="small">
                经度: {{ form.longitude.toFixed(6) }}
              </el-tag>
              <el-tag type="info" size="small">
                纬度: {{ form.latitude.toFixed(6) }}
              </el-tag>
            </div>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handleRegister"
            :loading="loading"
            style="width: 100%"
            size="large"
          >
            注册
          </el-button>
        </el-form-item>
        <el-form-item>
          <div class="login-link">
            已有账号？
            <el-link type="primary" @click="$router.push('/user/login')">
              立即登录
            </el-link>
          </div>
        </el-form-item>
      </el-form>
      <div class="register-footer">
        <el-link type="info" @click="$router.push('/')">
          <el-icon><ArrowLeft /></el-icon>
          返回首页
        </el-link>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Location, Aim } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import type { FormInstance, FormRules } from 'element-plus'
import request from '@/api/request'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const locating = ref(false)

const form = reactive({
  username: '',
  nickname: '',
  password: '',
  confirmPassword: '',
  email: '',
  phone: '',
  latitude: null as number | null,
  longitude: null as number | null,
  address: ''
})

const onUsernameInput = () => {
  form.username = form.username.replace(/[^a-zA-Z0-9_]/g, '')
}

const validateConfirmPassword = (rule: any, value: any, callback: any) => {
  if (value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在3-20个字符之间', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含英文字母、数字和下划线', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在6-20个字符之间', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
  email: [
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ]
}

const getCurrentLocation = () => {
  if (!navigator.geolocation) {
    ElMessage.warning('您的浏览器不支持地理定位')
    return
  }

  locating.value = true
  navigator.geolocation.getCurrentPosition(
    async (position) => {
      form.latitude = position.coords.latitude
      form.longitude = position.coords.longitude

      try {
        const res: any = await request.get('/geocode/reverse', {
          params: { lat: position.coords.latitude, lng: position.coords.longitude }
        })
        if (res.data) {
          const r = res.data
          form.address = r.address || r.formatted_addresses?.recommend || ''
        }
      } catch {
        // 逆地理编码失败，address 保持为空
      }

      ElMessage.success('定位成功')
      locating.value = false
    },
    (error) => {
      locating.value = false
      switch (error.code) {
        case error.PERMISSION_DENIED:
          ElMessage.error('定位权限被拒绝，请在浏览器设置中允许定位')
          break
        case error.POSITION_UNAVAILABLE:
          ElMessage.error('无法获取位置信息')
          break
        case error.TIMEOUT:
          ElMessage.error('定位超时，请重试')
          break
        default:
          ElMessage.error('定位失败，请重试')
      }
    },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
  )
}

const clearLocation = () => {
  form.latitude = null
  form.longitude = null
  form.address = ''
}

const handleRegister = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const result = await userStore.handleRegister({
          username: form.username,
          nickname: form.nickname || undefined,
          password: form.password,
          email: form.email || undefined,
          phone: form.phone,
          latitude: form.latitude || undefined,
          longitude: form.longitude || undefined,
          address: form.address || undefined
        })
        if (result.success) {
          ElMessage.success('注册成功，正在跳转...')
          setTimeout(() => {
            router.push('/user/home')
          }, 1000)
        } else {
          ElMessage.error(result.message || '注册失败')
        }
      } catch (error: any) {
        ElMessage.error(error.message || '注册失败')
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.user-register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-card {
  width: 100%;
  max-width: 450px;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.card-header {
  text-align: center;
}

.card-header h2 {
  font-size: 28px;
  margin: 0 0 10px 0;
  color: #303133;
}

.card-header p {
  color: #909399;
  margin: 0;
  font-size: 14px;
}

.location-section {
  width: 100%;
}

.location-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.location-input-row {
  display: flex;
  gap: 8px;
}

.location-input-row .el-input {
  flex: 1;
}

.locate-btn {
  flex-shrink: 0;
}

.location-coords {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.login-link {
  text-align: center;
  width: 100%;
  color: #909399;
}

.register-footer {
  text-align: center;
  margin-top: 20px;
}
</style>
