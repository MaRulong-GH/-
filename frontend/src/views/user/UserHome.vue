<template>
  <div class="user-home page-shell">
    <el-header class="user-header">
      <div class="header-content">
        <h2>用户中心</h2>
        <div class="header-actions">
          <span>欢迎，{{ userStore.username }}</span>
          <el-dropdown trigger="click" @command="handleUserCommand">
            <span class="user-dropdown">
              <el-icon><User /></el-icon>
              <span>账户</span>
              <el-icon class="dropdown-arrow"><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">我的信息</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-header>

    <div class="user-body">
      <div class="user-content">
        <el-row :gutter="16" class="feature-grid">
          <el-col :span="6">
            <el-card class="feature-card" shadow="never" @click="$router.push('/user/dog-registration')">
              <div class="card-icon">🐕</div>
              <h3>注册犬只</h3>
              <p>上传爱犬照片，建立专属档案</p>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="feature-card" shadow="never" @click="$router.push('/user/cat-registration')">
              <div class="card-icon">🐈</div>
              <h3>注册猫只</h3>
              <p>上传爱猫照片，建立专属档案</p>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="feature-card" shadow="never" @click="$router.push('/find-owner')">
              <div class="card-icon">🔍</div>
              <h3>搜索识别</h3>
              <p>上传照片寻找主人，匹配已注册宠物</p>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card class="feature-card" shadow="never" @click="$router.push('/user/dogs')">
              <div class="card-icon">📋</div>
              <h3>我的宠物</h3>
              <p>查看和管理已注册的宠物</p>
            </el-card>
          </el-col>
        </el-row>

        <el-card class="quick-card" shadow="never">
          <template #header>
            <h3>快速操作</h3>
          </template>
          <el-space wrap>
            <el-button type="primary" size="large" @click="$router.push('/user/dog-registration')">
              <el-icon><Plus /></el-icon>
              注册新犬只
            </el-button>
            <el-button type="warning" size="large" @click="$router.push('/user/cat-registration')">
              <el-icon><Plus /></el-icon>
              注册新猫只
            </el-button>
            <el-button size="large" @click="$router.push('/find-owner')">
              <el-icon><Search /></el-icon>
              开始搜索
            </el-button>
            <el-button size="large" @click="$router.push('/user/dogs')">
              <el-icon><List /></el-icon>
              查看我的宠物
            </el-button>
          </el-space>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Search, List, User, ArrowDown } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const handleLogout = () => {
  userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/user/login')
}

const handleUserCommand = (command: string) => {
  if (command === 'profile') {
    router.push('/user/profile')
    return
  }
  if (command === 'logout') {
    handleLogout()
  }
}
</script>

<style scoped>
.page-shell {
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background-color: #f5f7fa;
}

.user-header {
  flex: 0 0 64px;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 0 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 15px;
}

.user-dropdown {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  color: #606266;
  user-select: none;
}

.dropdown-arrow {
  font-size: 12px;
}

.user-body {
  flex: 1;
  min-height: 0;
  overflow: hidden;
  padding: 20px;
}

.user-content {
  max-width: 1200px;
  height: 100%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-height: 0;
}

.feature-grid {
  flex: 0 0 auto;
}

.feature-card {
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  height: 180px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.card-icon {
  font-size: 48px;
  margin-bottom: 15px;
}

.feature-card h3 {
  margin: 0 0 10px 0;
  color: #303133;
}

.feature-card p {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.quick-card {
  flex: 0 0 auto;
}

.quick-card :deep(.el-card__header) h3 {
  margin: 0;
}
</style>
