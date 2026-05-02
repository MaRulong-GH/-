<template>
  <div class="dashboard">
    <div class="dashboard-inner">
      <h2 class="dashboard-title">数据概览</h2>
      <el-row :gutter="20" class="row-gap">
        <!-- 左侧：纵向 4 张卡片（总用户数 + 3 个统计） -->
        <el-col :span="6">
          <div class="mini-stat-column">
            <el-card class="mini-card">
              <div class="stat-card">
                <div class="stat-icon users">👥</div>
                <div class="stat-content">
                  <div class="stat-value">{{ overview?.totalUsers ?? '-' }}</div>
                  <div class="stat-label">总用户数</div>
                </div>
              </div>
            </el-card>
            <el-card class="mini-card">
              <div class="stat-card small">
                <div class="stat-icon dogs">🐾</div>
                <div class="stat-content">
                  <div class="stat-value small-value">{{ totalPets }}</div>
                  <div class="stat-label">注册宠物</div>
                  <div class="stat-subline">犬 {{ overview?.totalDogs ?? '-' }} · 猫 {{ overview?.totalCats ?? 0 }}</div>
                </div>
              </div>
            </el-card>
            <el-card class="mini-card">
              <div class="stat-card small">
                <div class="stat-icon search">🔍</div>
                <div class="stat-content">
                  <div class="stat-value small-value">{{ overview?.totalSearchRecords ?? '-' }}</div>
                  <div class="stat-label">累计搜索次数</div>
                </div>
              </div>
            </el-card>
            <el-card class="mini-card">
              <div class="stat-card small">
                <div class="stat-icon success">✅</div>
                <div class="stat-content">
                  <div class="stat-value small-value">{{ overview?.totalMatchCount ?? '-' }}</div>
                  <div class="stat-label">成功匹配次数</div>
                </div>
              </div>
            </el-card>
          </div>
        </el-col>

        <!-- 右侧：最新搜索记录，与“总用户数”整列对齐 -->
        <el-col :span="18">
          <el-card>
            <div class="section-header">
              <span class="section-title">最新搜索记录</span>
              <span class="section-subtitle">最近 {{ overview?.latestRecords?.length || 0 }} 条</span>
            </div>
            <el-table
              :data="overview?.latestRecords || []"
              size="small"
              style="width: 100%"
              v-loading="loading"
              empty-text="暂无搜索记录"
            >
              <el-table-column prop="createdAt" label="时间" width="170">
                <template #default="{ row }">
                  {{ formatTime(row.createdAt) }}
                </template>
              </el-table-column>
              <el-table-column prop="matchedDogName" label="犬只" min-width="120" />
              <el-table-column prop="matchedOwnerName" label="主人" min-width="120" />
              <el-table-column
                label="相似度"
                width="120"
              >
                <template #default="{ row }">
                  <el-tag :type="getSimTagType(row.topSimilarity)" effect="plain">
                    {{ formatSimilarity(row.topSimilarity) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="row.status === 'SUCCESS' ? 'success' : row.status === 'FAILED' ? 'danger' : 'info'">
                    {{ formatStatus(row.status) }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { StatisticsOverview } from '@/api/adminStatistics'
import { getStatisticsOverview } from '@/api/adminStatistics'

const overview = ref<StatisticsOverview>()
const loading = ref(false)

const totalPets = computed(() => {
  const o = overview.value
  if (!o || o.totalDogs === undefined || o.totalDogs === null) return '-'
  const c = o.totalCats ?? 0
  return Number(o.totalDogs) + Number(c)
})

const fetchOverview = async () => {
  loading.value = true
  try {
    const res = await getStatisticsOverview()
    overview.value = res.data
  } finally {
    loading.value = false
  }
}

const formatSimilarity = (sim?: number) => {
  if (sim === undefined || sim === null) return '--'
  return (sim * 100).toFixed(1) + '%'
}

const getSimTagType = (sim?: number) => {
  if (!sim) return 'info'
  if (sim >= 0.9) return 'success'
  if (sim >= 0.7) return 'warning'
  return 'info'
}

const formatStatus = (status: string) => {
  if (status === 'SUCCESS') return '成功'
  if (status === 'FAILED') return '失败'
  if (status === 'NO_MATCH') return '未匹配'
  return status || '-'
}

const formatTime = (time: string) => {
  if (!time) return ''
  return time.replace('T', ' ').substring(0, 19)
}

onMounted(() => {
  fetchOverview()
})
</script>

<style scoped>
.dashboard {
  padding: 20px 0;
  background: #f5f7fa;
}

.dashboard-inner {
  max-width: 1200px;
  margin: 0 auto;
}

.dashboard-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #303133;
}

.row-gap {
  margin-top: 12px;
}

.mini-stat-column {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.mini-card {
  padding: 0;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 20px;
}

.stat-card.small {
  padding: 4px 0;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  color: #fff;
}

.stat-icon.users {
  background: linear-gradient(135deg, #409eff, #337ecc);
}

.stat-icon.dogs {
  background: linear-gradient(135deg, #67c23a, #529b2e);
}

.stat-icon.search {
  background: linear-gradient(135deg, #e6a23c, #c28b32);
}

.stat-icon.success {
  background: linear-gradient(135deg, #f56c6c, #d24a4a);
}

.stat-icon.today {
  width: 52px;
  height: 52px;
  font-size: 26px;
  background: linear-gradient(135deg, #6366f1, #4f46e5);
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 5px;
}

.small-value {
  font-size: 26px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.stat-subline {
  font-size: 12px;
  color: #606266;
  margin-top: 4px;
  line-height: 1.4;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
}

.section-subtitle {
  font-size: 13px;
  color: #909399;
}
</style>

