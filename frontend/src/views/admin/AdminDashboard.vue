<template>
  <div class="admin-dashboard">
    <el-header class="admin-header">
      <div class="header-content">
        <h2>管理后台</h2>
        <div class="header-actions">
          <span>欢迎，{{ userStore.username }}</span>
          <el-button type="text" @click="handleLogout">退出</el-button>
        </div>
      </div>
    </el-header>

    <div class="admin-body">
      <el-aside width="200px" class="admin-sidebar">
        <el-menu :default-active="activeMenu" @select="handleMenuSelect" router>
          <el-menu-item index="/admin/dashboard">
            <span>📊 数据概览</span>
          </el-menu-item>
          <el-menu-item index="/admin/dashboard/users">
            <span>👥 用户管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/dashboard/dogs">
            <span>🐕 犬只管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/dashboard/cats">
            <span>🐈 猫只管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/statistics">
            <span>📈 数据统计</span>
          </el-menu-item>
          <el-menu-item index="/admin/dashboard/ai-test">
            <span>🤖 AI服务测试</span>
          </el-menu-item>
          <el-menu-item index="/admin/dashboard/dog-registration">
            <span>🐕 犬只注册</span>
          </el-menu-item>
          <el-menu-item index="/admin/dashboard/cat-registration">
            <span>🐈 猫只注册</span>
          </el-menu-item>
          <el-sub-menu index="settings">
            <template #title>
              <span>⚙️ 系统设置</span>
            </template>
            <el-menu-item index="/admin/dashboard/dog-breeds">
              <span>🐶 宠物犬品种</span>
            </el-menu-item>
            <el-menu-item index="/admin/dashboard/cat-breeds">
              <span>🐱 宠物猫品种</span>
            </el-menu-item>
          </el-sub-menu>
        </el-menu>
      </el-aside>
      <el-main class="admin-main">
        <div class="admin-content">
          <router-view v-slot="{ Component }">
            <component :is="Component" class="admin-page-shell" />
          </router-view>
        </div>
      </el-main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const activeMenu = ref(route.path)

const handleMenuSelect = (key: string) => { activeMenu.value = key }
const handleLogout = () => { userStore.logout(); ElMessage.success('已退出登录'); router.push('/admin/login') }
</script>

<style scoped>
.admin-dashboard {
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #f5f7fa;
}

.admin-header {
  flex: 0 0 64px;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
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

.admin-body {
  flex: 1;
  display: flex;
  min-height: 0;
  overflow: hidden;
}

.admin-sidebar {
  flex: 0 0 200px;
  background: #fff;
  border-right: 1px solid #e4e7ed;
  overflow: hidden;
}

.admin-sidebar :deep(.el-menu) {
  height: 100%;
  border-right: none;
  overflow-y: auto;
}

.admin-main {
  flex: 1;
  min-width: 0;
  min-height: 0;
  padding: 16px;
  overflow: hidden;
  background: #f5f7fa;
}

.admin-content {
  height: 100%;
  min-height: 0;
  overflow: hidden;
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  box-sizing: border-box;
}

.admin-content :deep(.page-shell),
.admin-content :deep(.admin-page-shell) {
  height: 100%;
  min-height: 0;
}

.admin-content :deep(.page-shell) {
  display: flex;
  flex-direction: column;
}
</style>
