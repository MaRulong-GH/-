<template>
  <div class="user-profile">
    <el-page-header @back="$router.push('/user/home')" title="返回">
      <template #content>
        <span class="page-header-title">我的信息</span>
      </template>
    </el-page-header>

    <el-card style="margin-top: 20px" v-loading="loading">
      <template #header>
        <div class="card-header">
          <h3>个人信息</h3>
        </div>
      </template>

      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" disabled />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="新密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="留空则不修改密码"
            show-password
          />
        </el-form-item>
      </el-form>

      <div class="actions">
        <el-button @click="loadProfile">刷新</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">保存修改</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import { getMyProfile, updateMyProfile } from '@/api/me'

const loading = ref(false)
const submitting = ref(false)
const formRef = ref<FormInstance>()

const form = reactive({
  id: 0,
  username: '',
  email: '',
  phone: '',
  password: ''
})

const rules: FormRules = {
  email: [{ type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }]
}

const loadProfile = async () => {
  loading.value = true
  try {
    const res = await getMyProfile()
    if (res.code === 200 && res.data) {
      form.id = res.data.id
      form.username = res.data.username
      form.email = res.data.email || ''
      form.phone = res.data.phone || ''
      form.password = ''
    }
  } catch (e: any) {
    ElMessage.error(e.message || '加载个人信息失败')
  } finally {
    loading.value = false
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    submitting.value = true
    try {
      const payload: any = {
        email: form.email,
        phone: form.phone
      }
      if (form.password) payload.password = form.password
      const res = await updateMyProfile(payload)
      if (res.code === 200) {
        ElMessage.success('保存成功')
        form.password = ''
        await loadProfile()
      }
    } catch (e: any) {
      ElMessage.error(e.message || '保存失败')
    } finally {
      submitting.value = false
    }
  })
}

onMounted(loadProfile)
</script>

<style scoped>
.user-profile {
  padding: 20px;
  max-width: 900px;
  margin: 0 auto;
}

.page-header-title {
  font-size: 18px;
  font-weight: 500;
}

.actions {
  margin-top: 10px;
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>

