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
              v-if="scope.row.imagePath"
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
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMyDogs, deleteMyDog, type MyDog } from '@/api/dog'

const dogs = ref<MyDog[]>([])
const loading = ref(false)

onMounted(() => {
  loadDogs()
})

const loadDogs = async () => {
  loading.value = true
  try {
    const res = await getMyDogs()
    if (res.code === 200 && res.data) {
      dogs.value = res.data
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
  return `/api/v1/uploads/${path}`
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
</style>

