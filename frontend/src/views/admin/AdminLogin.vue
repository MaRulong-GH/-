<template>
  <div class="admin-login-container">
    <div class="login-wrapper">
      <div class="login-left">
        <div class="login-brand">
          <h1>🐕 宠物犬识别</h1>
          <h2>管理后台</h2>
          <p>系统管理与数据统计</p>
        </div>
        <div class="login-features">
          <div class="feature-item">
            <span class="feature-icon">👥</span>
            <span>用户管理</span>
          </div>
          <div class="feature-item">
            <span class="feature-icon">📊</span>
            <span>数据统计</span>
          </div>
          <div class="feature-item">
            <span class="feature-icon">⚙️</span>
            <span>系统配置</span>
          </div>
        </div>
      </div>
      <div class="login-right">
        <el-card class="login-card" shadow="never">
          <template #header>
            <div class="card-header">
              <h3>管理员登录</h3>
              <p>请输入管理员账号和密码</p>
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
                placeholder="请输入用户名"
                prefix-icon="User"
                clearable
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="form.password"
                type="password"
                placeholder="请输入密码"
                prefix-icon="Lock"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>
            <el-form-item>
              <el-checkbox v-model="remember">记住我</el-checkbox>
              <el-link type="primary" :underline="false" class="forgot-link">
                忘记密码？
              </el-link>
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                @click="handleLogin"
                :loading="loading"
                style="width: 100%"
                size="large"
              >
                登录
              </el-button>
            </el-form-item>
          </el-form>
          <div class="login-footer">
            <el-link type="info" @click="$router.push('/')">
              <el-icon><ArrowLeft /></el-icon>
              返回首页
            </el-link>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import type { FormInstance, FormRules } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref<FormInstance>()
const loading = ref(false)
const remember = ref(false)

const form = reactive({
  username: '',
  password: ''
})

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const result = await userStore.handleLogin(form)
        if (result.success) {
          ElMessage.success('登录成功')
          // 检查用户角色，如果是管理员则跳转到管理后台
          const userInfo = userStore.userInfo
          if (userInfo?.role === 'ADMIN' || userInfo?.roles?.includes('ADMIN')) {
            router.push('/admin/dashboard')
          } else {
            ElMessage.warning('您没有管理员权限')
          }
        } else {
          ElMessage.error(result.message || '登录失败')
        }
      } catch (error: any) {
        ElMessage.error(error.message || '登录失败')
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.admin-login-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.login-wrapper {
  display: flex;
  max-width: 1000px;
  width: 100%;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.login-left {
  flex: 1;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 60px 40px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.login-brand h1 {
  font-size: 48px;
  margin: 0 0 10px 0;
}

.login-brand h2 {
  font-size: 32px;
  margin: 0 0 10px 0;
  font-weight: normal;
}

.login-brand p {
  font-size: 18px;
  opacity: 0.9;
  margin: 0 0 60px 0;
}

.login-features {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 15px;
  font-size: 18px;
}

.feature-icon {
  font-size: 24px;
}

.login-right {
  flex: 1;
  padding: 60px 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-card {
  width: 100%;
  max-width: 400px;
  border: none;
}

.card-header {
  text-align: center;
}

.card-header h3 {
  font-size: 28px;
  margin: 0 0 10px 0;
  color: #303133;
}

.card-header p {
  color: #909399;
  margin: 0;
  font-size: 14px;
}

.forgot-link {
  float: right;
}

.login-footer {
  text-align: center;
  margin-top: 20px;
}
</style>

