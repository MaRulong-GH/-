<template>
  <div class="portal-home">
    <!-- 顶部导航 -->
    <el-header class="portal-header">
      <div class="header-container">
        <div class="logo">
          <h1>🐕 宠物犬识别服务</h1>
        </div>
        <el-menu
          mode="horizontal"
          :default-active="activeMenu"
          class="portal-menu"
          @select="handleMenuSelect"
        >
          <el-menu-item index="home">首页</el-menu-item>
          <el-menu-item index="service">服务介绍</el-menu-item>
          <el-menu-item index="about">关于我们</el-menu-item>
          <el-menu-item index="contact">联系我们</el-menu-item>
        </el-menu>
        <div class="header-actions">
          <el-button type="primary" @click="$router.push('/user/login')">用户登录</el-button>
          <el-button @click="$router.push('/admin/login')">管理后台</el-button>
        </div>
      </div>
    </el-header>

    <!-- 主要内容区域 -->
    <el-main class="portal-main">
      <!-- 轮播图/横幅 -->
      <section class="hero-section">
        <div class="hero-content">
          <h2 class="hero-title">智能宠物犬识别系统</h2>
          <p class="hero-subtitle">基于AI技术的精准识别，让走失的宠物快速回家</p>
          <div class="hero-buttons">
            <el-button type="primary" size="large" @click="$router.push('/user/register')">
              立即注册账号
            </el-button>
            <el-button size="large" @click="$router.push('/find-owner')">
              寻找主人
            </el-button>
          </div>
        </div>
        <div class="hero-image">
          <div v-if="searchRecords.length" class="search-carousel-wrapper">
            <div class="carousel-title">最新识别记录</div>
            <el-carousel height="220px" :interval="4000" indicator-position="outside">
              <el-carousel-item v-for="record in searchRecords" :key="record.id">
                <div class="carousel-card">
                  <div class="carousel-images">
                    <div class="carousel-img-box">
                      <img
                        v-if="getImageUrl(record.searchImagePath)"
                        :src="getImageUrl(record.searchImagePath)"
                        alt="搜索图片"
                        class="carousel-img"
                        @error="handleImgError"
                      />
                      <div v-else class="carousel-img-empty">搜索图片</div>
                      <span class="img-label">上传照片</span>
                    </div>
                    <div class="carousel-arrow">→</div>
                    <div class="carousel-img-box">
                      <img
                        v-if="getImageUrl(record.matchedDogImage)"
                        :src="getImageUrl(record.matchedDogImage)"
                        alt="匹配犬只"
                        class="carousel-img"
                        @error="handleImgError"
                      />
                      <div v-else class="carousel-img-empty">未匹配</div>
                      <span class="img-label">匹配结果</span>
                    </div>
                  </div>
                  <div class="carousel-info">
                    <p v-if="record.matchedDogName">
                      <strong>犬只：</strong>{{ record.matchedDogName }}
                    </p>
                    <p v-if="record.matchedOwnerName">
                      <strong>主人：</strong>{{ record.matchedOwnerName }}
                    </p>
                    <p>
                      <strong>相似度：</strong>
                      <span class="similarity-tag" :class="getSimilarityClass(record.topSimilarity)">
                        {{ formatSimilarity(record.topSimilarity) }}
                      </span>
                    </p>
                    <p class="record-time">{{ formatTime(record.createdAt) }}</p>
                  </div>
                </div>
              </el-carousel-item>
            </el-carousel>
          </div>
          <div v-else class="hero-placeholder">
            <span class="hero-icon">🐕</span>
            <p>智能识别</p>
          </div>
        </div>
      </section>

      <!-- 功能特点 -->
      <section class="features-section">
        <h2 class="section-title">核心功能</h2>
        <el-row :gutter="30">
          <el-col :span="8">
            <el-card class="feature-card">
              <template #header>
                <div class="feature-icon">📸</div>
                <h3>图片识别</h3>
              </template>
              <p>上传宠物照片，快速识别并匹配已注册的宠物信息</p>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card class="feature-card">
              <template #header>
                <div class="feature-icon">🎥</div>
                <h3>视频识别</h3>
              </template>
              <p>支持视频上传，自动提取关键帧进行多角度识别</p>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card class="feature-card">
              <template #header>
                <div class="feature-icon">🔍</div>
                <h3>精准搜索</h3>
              </template>
              <p>基于深度学习的特征提取，搜索准确率高达90%以上</p>
            </el-card>
          </el-col>
        </el-row>
      </section>

      <!-- 使用流程 -->
      <section class="process-section">
        <h2 class="section-title">使用流程</h2>
        <el-steps :active="0" align-center>
          <el-step title="注册宠物" description="上传宠物照片或视频，完成身份注册" />
          <el-step title="特征提取" description="AI自动提取宠物特征，建立唯一身份档案" />
          <el-step title="快速搜索" description="上传照片即可快速检索匹配的宠物信息" />
          <el-step title="成功匹配" description="找到匹配的宠物，联系主人完成寻回" />
        </el-steps>
      </section>

      <!-- 统计数据 -->
      <section class="stats-section">
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-number">100万+</div>
              <div class="stat-label">注册宠物</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-number">90%+</div>
              <div class="stat-label">识别准确率</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-number">1秒</div>
              <div class="stat-label">搜索响应时间</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-item">
              <div class="stat-number">1000+</div>
              <div class="stat-label">成功寻回案例</div>
            </div>
          </el-col>
        </el-row>
      </section>
    </el-main>

    <!-- 页脚 -->
    <el-footer class="portal-footer">
      <div class="footer-content">
        <p>&copy; 2024 宠物犬识别服务系统. All rights reserved.</p>
      </div>
    </el-footer>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getLatestSearchRecords, type SearchRecordItem } from '@/api/search'

const router = useRouter()
const activeMenu = ref('home')
const searchRecords = ref<SearchRecordItem[]>([])
const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || '/api/v1'

const handleMenuSelect = (key: string) => {
  activeMenu.value = key
}

const getImageUrl = (path?: string) => {
  if (!path) return ''
  if (/^https?:\/\//i.test(path) || path.startsWith('data:') || path.startsWith('blob:')) return path
  if (path.startsWith('/api/')) return path
  return path.startsWith('/') ? `${apiBaseUrl}${path}` : `${apiBaseUrl}/${path}`
}

const handleImgError = (event: Event) => {
  const img = event.target as HTMLImageElement
  img.style.display = 'none'
}

const fetchLatestRecords = async () => {
  try {
    const res: any = await getLatestSearchRecords(5)
    searchRecords.value = res.data || []
  } catch {
    searchRecords.value = []
  }
}

const formatSimilarity = (sim?: number) => {
  if (sim === undefined || sim === null) return '未知'
  return (sim * 100).toFixed(1) + '%'
}

const getSimilarityClass = (sim?: number) => {
  if (!sim) return 'low'
  if (sim >= 0.9) return 'high'
  if (sim >= 0.7) return 'medium'
  return 'low'
}

const formatTime = (dateStr?: string) => {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

onMounted(() => {
  fetchLatestRecords()
})
</script>

<style scoped>
.portal-home {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.portal-header {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 0;
  height: 70px;
}

.header-container {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  padding: 0 20px;
}

.logo h1 {
  margin: 0;
  font-size: 24px;
  color: #409eff;
}

.portal-menu {
  border-bottom: none;
  flex: 1;
  justify-content: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.portal-main {
  flex: 1;
  padding: 0;
}

.hero-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 80px 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 60px;
  max-width: 1200px;
  margin: 0 auto;
}

.hero-content {
  flex: 1;
  max-width: 500px;
}

.hero-title {
  font-size: 48px;
  margin: 0 0 20px 0;
  font-weight: bold;
}

.hero-subtitle {
  font-size: 20px;
  margin: 0 0 40px 0;
  opacity: 0.9;
}

.hero-buttons {
  display: flex;
  gap: 20px;
}

.hero-image {
  flex: 1;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-placeholder {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 20px;
  padding: 60px 40px;
  backdrop-filter: blur(10px);
}

.hero-icon {
  font-size: 120px;
  display: block;
  margin-bottom: 20px;
}

.hero-placeholder p {
  font-size: 24px;
  margin: 0;
  opacity: 0.9;
}

.search-carousel-wrapper {
  background: rgba(255, 255, 255, 0.12);
  border-radius: 16px;
  padding: 20px 24px 12px;
  backdrop-filter: blur(10px);
  min-width: 380px;
  max-width: 460px;
}

.carousel-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 12px;
  text-align: center;
  opacity: 0.95;
  letter-spacing: 1px;
}

.carousel-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 4px 0;
}

.carousel-images {
  display: flex;
  align-items: center;
  gap: 12px;
}

.carousel-img-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.carousel-img {
  width: 100px;
  height: 100px;
  object-fit: cover;
  border-radius: 10px;
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.carousel-img-empty {
  width: 100px;
  height: 100px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  opacity: 0.6;
  border: 2px dashed rgba(255, 255, 255, 0.2);
}

.img-label {
  font-size: 12px;
  opacity: 0.7;
}

.carousel-arrow {
  font-size: 28px;
  opacity: 0.6;
  margin-bottom: 20px;
}

.carousel-info {
  text-align: center;
  font-size: 13px;
  line-height: 1.6;
}

.carousel-info p {
  margin: 2px 0;
}

.similarity-tag {
  padding: 1px 8px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 600;
}

.similarity-tag.high {
  background: rgba(103, 194, 58, 0.3);
  color: #a0f060;
}

.similarity-tag.medium {
  background: rgba(230, 162, 60, 0.3);
  color: #f0c060;
}

.similarity-tag.low {
  background: rgba(245, 108, 108, 0.3);
  color: #f0a0a0;
}

.record-time {
  font-size: 11px;
  opacity: 0.5;
}

.features-section,
.process-section,
.stats-section {
  max-width: 1200px;
  margin: 80px auto;
  padding: 0 20px;
}

.section-title {
  text-align: center;
  font-size: 36px;
  margin-bottom: 50px;
  color: #303133;
}

.feature-card {
  text-align: center;
  height: 100%;
}

.feature-icon {
  font-size: 48px;
  margin-bottom: 20px;
}

.feature-card h3 {
  margin: 0 0 20px 0;
  font-size: 24px;
}

.process-section {
  background: #f5f7fa;
  padding: 60px 20px;
  border-radius: 8px;
}

.stats-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 60px 20px;
  border-radius: 8px;
}

.stat-item {
  text-align: center;
}

.stat-number {
  font-size: 48px;
  font-weight: bold;
  margin-bottom: 10px;
}

.stat-label {
  font-size: 18px;
  opacity: 0.9;
}

.portal-footer {
  background: #303133;
  color: white;
  text-align: center;
  padding: 30px 0;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
}
</style>

