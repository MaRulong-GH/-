<template>
  <div class="admin-dashboard">
    <el-container>
      <el-header class="admin-header">
        <div class="header-content">
          <h2>管理后台</h2>
          <div class="header-actions">
            <span>欢迎，{{ userStore.username }}</span>
            <el-button type="text" @click="handleLogout">退出</el-button>
          </div>
        </div>
      </el-header>
      <el-container>
        <el-aside width="200px" class="admin-sidebar">
          <el-menu
            :default-active="activeMenu"
            @select="handleMenuSelect"
            router
          >
            <el-menu-item index="/admin/dashboard">
              <span>📊 数据概览</span>
            </el-menu-item>
            <el-menu-item index="/admin/dashboard/users">
              <span>👥 用户管理</span>
            </el-menu-item>
            <el-menu-item index="/admin/dashboard/dogs">
              <span>🐕 犬只管理</span>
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
            <el-sub-menu index="settings">
              <template #title>
                <span>⚙️ 系统设置</span>
              </template>
              <el-menu-item index="/admin/dashboard/dog-breeds">
                <span>🐶 宠物犬品种</span>
              </el-menu-item>
            </el-sub-menu>
          </el-menu>
        </el-aside>
        <el-main class="admin-main">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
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

const handleMenuSelect = (key: string) => {
  activeMenu.value = key
}

const handleLogout = () => {
  userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/admin/login')
}
</script>

<style scoped>
.admin-dashboard {
  height: 100vh;
}

.admin-header {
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

.admin-sidebar {
  background: #fff;
  border-right: 1px solid #e4e7ed;
}

.admin-main {
  background: #f5f7fa;
  padding: 20px;
}
</style>

