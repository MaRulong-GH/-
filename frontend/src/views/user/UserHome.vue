<template>
  <div class="user-home">
    <el-container>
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

      <el-main class="user-main">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-card class="feature-card" @click="$router.push('/user/dog-registration')">
              <div class="card-icon">📸</div>
              <h3>注册犬只</h3>
              <p>上传您的爱犬照片，建立专属档案</p>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card class="feature-card" @click="$router.push('/user/search')">
              <div class="card-icon">🔍</div>
              <h3>搜索识别</h3>
              <p>通过图片快速检索已注册犬只</p>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card class="feature-card" @click="$router.push('/user/dogs')">
              <div class="card-icon">📋</div>
              <h3>我的犬只</h3>
              <p>查看和管理您已注册的犬只</p>
            </el-card>
          </el-col>
        </el-row>

        <el-card style="margin-top: 20px">
          <template #header>
            <h3>快速操作</h3>
          </template>
          <el-space wrap>
            <el-button type="primary" size="large" @click="$router.push('/user/dog-registration')">
              <el-icon><Plus /></el-icon>
              注册新犬只
            </el-button>
            <el-button size="large" @click="$router.push('/user/search')">
              <el-icon><Search /></el-icon>
              开始搜索
            </el-button>
            <el-button size="large" @click="$router.push('/user/dogs')">
              <el-icon><List /></el-icon>
              查看我的犬只
            </el-button>
          </el-space>
        </el-card>
      </el-main>
    </el-container>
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
.user-home {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.user-header {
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

.user-main {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.feature-card {
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  height: 200px;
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
</style>

