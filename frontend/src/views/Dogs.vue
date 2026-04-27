<template>
  <div class="dogs-page">
    <el-page-header @back="$router.push('/user/home')" title="返回">
      <template #content>
        <span class="page-header-title">我的犬只</span>
      </template>
    </el-page-header>

<el-card style="margin-top: 20px">
      <template #header>
        <div class="header">
          <h3>犬只列表</h3>
          <el-button type="primary" @click="$router.push('/user/dog-registration')">
            去注册新犬只
          </el-button>
        </div>
      </template>

      <el-empty v-if="!dogs.length && !loading" description="暂无犬只档案，先去注册一只吧" />

      <el-table v-else :data="dogs" v-loading="loading" stripe style="width: 100%">
        <el-table-column label="照片" width="120">
          <template #default="scope">
            <img
              v-if="buildImageUrl(scope.row.imagePath)"
              :src="buildImageUrl(scope.row.imagePath)"
              class="dog-thumb"
              alt=""
            />
            <div v-else class="thumb-placeholder">无</div>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="名称" width="140" />
        <el-table-column prop="breed" label="品种" width="160" />
        <el-table-column prop="color" label="毛色" width="120" />
        <el-table-column prop="status" label="状态" width="120" />
        <el-table-column prop="createdAt" label="创建时间" width="180" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="scope">
            <el-button type="danger" link @click="handleDelete(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination" v-if="dogs.length">
        <el-pagination
          v-model:current-page="pagination.current"
          v-model:page-size="pagination.size"
          :total="pagination.total"
          :page-sizes="[5, 10, 20]"
          layout="total, sizes, prev, pager, next, jumper"
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMyDogs, deleteMyDog, type MyDog } from '@/api/dog'
import type { PageResult } from '@/api/user'

const dogs = ref<MyDog[]>([])
const loading = ref(false)

const pagination = reactive({
  current: 1,
  size: 10,
  total: 0
})

onMounted(() => {
  loadDogs()
})

const loadDogs = async () => {
  loading.value = true
  try {
    const res = await getMyDogs({
      page: pagination.current,
      size: pagination.size
    })
    if (res.code === 200 && res.data) {
      const data = res.data as PageResult<MyDog>
      dogs.value = data.records
      pagination.total = data.total
      pagination.current = data.current
      pagination.size = data.size
    }
  } catch (e: any) {
    ElMessage.error(e.message || '加载犬只列表失败')
  } finally {
    loading.value = false
  }
}

const handleDelete = async (dogId: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该犬只档案吗？此操作不可恢复。', '提示', {
      type: 'warning'
    })
    const res = await deleteMyDog(dogId)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      await loadDogs()
    }
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '删除失败')
    }
  }
}

const buildImageUrl = (path?: string) => {
  if (!path) return ''
  if (path.startsWith('http://') || path.startsWith('https://') || path.startsWith('data:') || path.startsWith('blob:')) return path
  return path.startsWith('/api/v1/') ? path : `/api/v1/${path.replace(/^\//, '')}`
}

const handlePageChange = (page: number) => {
  pagination.current = page
  loadDogs()
}

const handleSizeChange = (size: number) => {
  pagination.size = size
  pagination.current = 1
  loadDogs()
}
</script>

<style scoped>
.dogs-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-header-title {
  font-size: 18px;
  font-weight: 500;
}

.dog-thumb {
  width: 88px;
  height: 66px;
  object-fit: cover;
  border-radius: 6px;
  border: 1px solid #ebeef5;
}

.thumb-placeholder {
  width: 88px;
  height: 66px;
  border-radius: 6px;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #c0c4cc;
}

.pagination {
  margin-top: 16px;
  text-align: right;
}
</style>

