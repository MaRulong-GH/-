<template>
  <div class="dog-management page-shell">
    <div class="page-header">
      <div>
        <h3>犬只管理</h3>
        <p>支持按名称、主人和状态筛选犬只</p>
      </div>
    </div>
    <el-card class="page-card" shadow="never">
      <template #header>
        <div class="card-header">
          <span>犬只列表</span>
        </div>
      </template>

      <div class="card-body">
        <!-- 搜索表单 -->
        <el-form :inline="true" :model="queryParams" class="search-form">
          <el-form-item label="犬只名称">
            <el-input v-model="queryParams.name" placeholder="请输入犬只名称" clearable @clear="handleSearch" />
          </el-form-item>
          <el-form-item label="主人用户名">
            <el-input v-model="queryParams.ownerUsername" placeholder="请输入主人用户名" clearable @clear="handleSearch" />
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="queryParams.status" placeholder="请选择状态" clearable @clear="handleSearch">
              <el-option label="全部" :value="undefined" />
              <el-option label="正常" value="ACTIVE" />
              <el-option label="禁用" value="INACTIVE" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">查询</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>

        <div class="table-wrap">
          <!-- 犬只表格 -->
          <el-table :data="dogList" v-loading="loading" stripe height="100%">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column label="照片" width="120">
              <template #default="scope">
                <img v-if="resolveImageUrl(scope.row.imagePath)" :src="resolveImageUrl(scope.row.imagePath)" class="dog-thumb" alt="" />
                <div v-else class="thumb-placeholder">无</div>
              </template>
            </el-table-column>
            <el-table-column prop="name" label="名称" width="140" />
            <el-table-column prop="breed" label="品种" width="160" />
            <el-table-column prop="color" label="毛色" width="120" />
            <el-table-column prop="status" label="状态" width="120">
              <template #default="scope">
                <el-tag>{{ scope.row.status || '未知' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="ownerUsername" label="主人用户名" width="160" />
            <el-table-column prop="ownerPhone" label="主人手机号" width="160" />
            <el-table-column prop="createdAt" label="创建时间" width="180" />
          </el-table>
        </div>

        <div class="pagination">
          <el-pagination
            v-model:current-page="pagination.current"
            v-model:page-size="pagination.size"
            :page-sizes="[10, 20, 50, 100]"
            :total="pagination.total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handlePageChange"
          />
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getAdminDogList, type AdminDog, type DogQueryParams } from '@/api/adminDog'
import type { PageResult } from '@/api/user'

const loading = ref(false)
const dogList = ref<AdminDog[]>([])

const resolveImageUrl = (path?: string) => {
  if (!path) return ''
  if (path.startsWith('http://') || path.startsWith('https://') || path.startsWith('data:') || path.startsWith('blob:')) return path
  return path.startsWith('/api/v1/') ? path : `/api/v1/${path.replace(/^\//, '')}`
}

const queryParams = reactive<DogQueryParams>({
  name: '',
  ownerUsername: '',
  status: undefined,
  page: 1,
  size: 10
})

const pagination = reactive({
  current: 1,
  size: 10,
  total: 0
})

const fetchData = async () => {
  loading.value = true
  try {
    const params: DogQueryParams = {
      name: queryParams.name || undefined,
      ownerUsername: queryParams.ownerUsername || undefined,
      status: queryParams.status,
      page: pagination.current,
      size: pagination.size
    }
    const res = await getAdminDogList(params)
    const data = res.data as PageResult<AdminDog>
    dogList.value = data.records
    pagination.total = data.total
    pagination.size = data.size
    pagination.current = data.current
  } catch (e) {
    ElMessage.error('获取犬只列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.current = 1
  fetchData()
}

const handleReset = () => {
  queryParams.name = ''
  queryParams.ownerUsername = ''
  queryParams.status = undefined
  pagination.current = 1
  fetchData()
}

const handleSizeChange = (size: number) => {
  pagination.size = size
  fetchData()
}

const handlePageChange = (page: number) => {
  pagination.current = page
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.page-shell {
  height: 100%;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.page-header {
  flex: 0 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.page-header h3 {
  margin: 0;
  font-size: 18px;
}

.page-header p {
  margin: 6px 0 0;
  color: #909399;
  font-size: 13px;
}

.page-card {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.page-card :deep(.el-card__body) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-body {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.search-form {
  margin-bottom: 16px;
  flex: 0 0 auto;
}

.table-wrap {
  flex: 1;
  min-height: 0;
  overflow: auto;
}

.pagination {
  margin-top: 16px;
  flex: 0 0 auto;
  text-align: right;
}

.dog-thumb {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 4px;
}

.thumb-placeholder {
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f5f5;
  color: #c0c4cc;
  border-radius: 4px;
  font-size: 12px;
}
</style>

