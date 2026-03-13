<template>
  <div class="page">
    <div class="page-header">
      <h2>系统设置 · 宠物犬品种</h2>
      <div class="actions">
        <el-input
          v-model="keyword"
          placeholder="按名称或别名搜索"
          size="small"
          clearable
          class="search-input"
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        />
        <el-button type="primary" size="small" @click="handleSearch">搜索</el-button>
        <el-button type="primary" plain size="small" @click="openCreateDialog">新增品种</el-button>
      </div>
    </div>

    <el-card>
      <el-table
        :data="tableData"
        v-loading="loading"
        size="small"
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="品种名称" min-width="160" />
        <el-table-column prop="alias" label="英文名/别名" min-width="160" />
        <el-table-column prop="description" label="说明" min-width="220" show-overflow-tooltip />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          background
          layout="prev, pager, next, jumper, total"
          :total="total"
          v-model:current-page="page"
          :page-size="size"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="editing ? '编辑品种' : '新增品种'"
      width="480px"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="品种名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入品种名称" />
        </el-form-item>
        <el-form-item label="英文名/别名" prop="alias">
          <el-input v-model="form.alias" placeholder="可选，例如 Labrador Retriever" />
        </el-form-item>
        <el-form-item label="说明" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="可选，补充说明"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="handleSubmit">保 存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  type DogBreed,
  fetchDogBreedsPage,
  createDogBreed,
  updateDogBreed,
  deleteDogBreed
} from '@/api/dogBreed'

const loading = ref(false)
const tableData = ref<DogBreed[]>([])
const keyword = ref('')
const page = ref(1)
const size = ref(10)
const total = ref(0)

const dialogVisible = ref(false)
const editing = ref(false)
const currentId = ref<number | null>(null)
const formRef = ref<FormInstance>()
const form = reactive<DogBreed>({
  name: '',
  alias: '',
  description: ''
})

const rules: FormRules = {
  name: [
    { required: true, message: '请输入品种名称', trigger: 'blur' },
    { min: 1, max: 100, message: '长度在 1-100 个字符内', trigger: 'blur' }
  ],
  alias: [
    { max: 100, message: '最长 100 个字符', trigger: 'blur' }
  ],
  description: [
    { max: 500, message: '最长 500 个字符', trigger: 'blur' }
  ]
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await fetchDogBreedsPage({
      keyword: keyword.value || undefined,
      page: page.value,
      size: size.value
    })
    const data = res.data
    tableData.value = data.records || []
    total.value = data.total || 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  page.value = 1
  fetchData()
}

const resetForm = () => {
  form.name = ''
  form.alias = ''
  form.description = ''
}

const openCreateDialog = () => {
  editing.value = false
  currentId.value = null
  resetForm()
  dialogVisible.value = true
}

const openEditDialog = (row: DogBreed) => {
  editing.value = true
  currentId.value = row.id ?? null
  form.name = row.name
  form.alias = row.alias || ''
  form.description = row.description || ''
  dialogVisible.value = true
}

const handleSubmit = () => {
  if (!formRef.value) return
  formRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      if (editing.value && currentId.value != null) {
        await updateDogBreed(currentId.value, {
          name: form.name.trim(),
          alias: form.alias?.trim() || '',
          description: form.description?.trim() || ''
        })
        ElMessage.success('更新成功')
      } else {
        await createDogBreed({
          name: form.name.trim(),
          alias: form.alias?.trim() || '',
          description: form.description?.trim() || ''
        })
        ElMessage.success('创建成功')
      }
      dialogVisible.value = false
      fetchData()
    } catch (e: any) {
      ElMessage.error(e?.message || '保存失败')
    }
  })
}

const handleDelete = (row: DogBreed) => {
  if (!row.id) return
  ElMessageBox.confirm(`确定要删除品种「${row.name}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteDogBreed(row.id!)
      ElMessage.success('删除成功')
      fetchData()
    } catch (e: any) {
      ElMessage.error(e?.message || '删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.page {
  padding: 10px 0;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.page-header h2 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.search-input {
  width: 220px;
}

.pagination {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}
</style>

