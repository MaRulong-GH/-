<template>
  <div class="user-management page-shell">
    <div class="page-header">
      <div>
        <h3>用户管理</h3>
        <p>支持按用户名、邮箱和状态筛选用户</p>
      </div>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增用户
      </el-button>
    </div>

    <el-card class="page-card" shadow="never">
      <template #header>
        <div class="card-header">
          <span>用户列表</span>
        </div>
      </template>

      <div class="card-body">
        <!-- 搜索表单 -->
        <el-form :inline="true" :model="queryParams" class="search-form">
          <el-form-item label="用户名">
            <el-input
              v-model="queryParams.username"
              placeholder="请输入用户名"
              clearable
              @clear="handleSearch"
            />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input
              v-model="queryParams.email"
              placeholder="请输入邮箱"
              clearable
              @clear="handleSearch"
            />
          </el-form-item>
          <el-form-item label="状态">
            <el-select
              v-model="queryParams.status"
              placeholder="请选择状态"
              clearable
              @clear="handleSearch"
            >
              <el-option label="全部" :value="undefined" />
              <el-option label="正常" :value="1" />
              <el-option label="禁用" :value="0" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">查询</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>

        <div class="table-wrap">
          <!-- 用户表格 -->
          <el-table :data="userList" v-loading="loading" stripe height="100%">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="username" label="用户名" width="150" />
            <el-table-column prop="email" label="邮箱" width="200" />
            <el-table-column prop="phone" label="手机号" width="150" />
            <el-table-column prop="address" label="位置" min-width="180" show-overflow-tooltip>
              <template #default="scope">
                <span v-if="scope.row.address">{{ scope.row.address }}</span>
                <span v-else style="color: #c0c4cc">未设置</span>
              </template>
            </el-table-column>
            <el-table-column prop="roles" label="角色" width="150">
              <template #default="scope">
                <el-tag
                  v-for="role in scope.row.roles"
                  :key="role"
                  :type="role === 'ADMIN' ? 'danger' : 'primary'"
                  style="margin-right: 5px"
                >
                  {{ role === 'ADMIN' ? '管理员' : '普通用户' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
                  {{ scope.row.status === 1 ? '正常' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="createdAt" label="创建时间" width="180">
              <template #default="scope">
                {{ formatDateTime(scope.row.createdAt) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="280" fixed="right">
              <template #default="scope">
                <el-button type="primary" size="small" @click="handleEdit(scope.row)">编辑</el-button>
                <el-button type="warning" size="small" @click="handleEditRoles(scope.row)">角色</el-button>
                <el-button
                  :type="scope.row.status === 1 ? 'danger' : 'success'"
                  size="small"
                  @click="handleToggleStatus(scope.row)"
                >
                  {{ scope.row.status === 1 ? '禁用' : '启用' }}
                </el-button>
                <el-button type="danger" size="small" @click="handleDelete(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 分页 -->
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

    <!-- 新增/编辑用户对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
      @close="handleDialogClose"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="80px"
      >
        <el-form-item label="用户名" prop="username" v-if="!isEdit">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="用户名" v-else>
          <el-input v-model="form.username" disabled />
        </el-form-item>
        <el-form-item label="密码" prop="password" v-if="!isEdit">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            show-password
          />
        </el-form-item>
        <el-form-item label="新密码" prop="password" v-else>
          <el-input
            v-model="form.password"
            type="password"
            placeholder="留空则不修改密码"
            show-password
          />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="位置">
          <el-input v-model="form.address" placeholder="请输入地址" clearable />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="form.status">
            <el-radio :label="1">正常</el-radio>
            <el-radio :label="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="角色" prop="roleCode" v-if="!isEdit">
          <el-select v-model="form.roleCode" placeholder="请选择角色">
            <el-option label="普通用户" value="USER" />
            <el-option label="管理员" value="ADMIN" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 编辑角色对话框 -->
    <el-dialog
      v-model="roleDialogVisible"
      title="编辑用户角色"
      width="400px"
    >
      <el-checkbox-group v-model="selectedRoles">
        <el-checkbox label="USER">普通用户</el-checkbox>
        <el-checkbox label="ADMIN">管理员</el-checkbox>
      </el-checkbox-group>
      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRoleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'
import { formatDateTime } from '@/utils/date'
import {
  getUserList,
  createUser,
  updateUser,
  deleteUser,
  updateUserRoles,
  updateUserStatus,
  type User,
  type UserQueryParams,
  type UserCreateRequest,
  type UserUpdateRequest,
  type PageResult
} from '@/api/user'

const loading = ref(false)
const submitting = ref(false)
const userList = ref<User[]>([])
const dialogVisible = ref(false)
const roleDialogVisible = ref(false)
const isEdit = ref(false)
const currentUserId = ref<number | null>(null)
const selectedRoles = ref<string[]>([])
const formRef = ref<FormInstance>()

const queryParams = reactive<UserQueryParams>({
  username: '',
  email: '',
  status: undefined,
  page: 1,
  size: 10
})

const pagination = reactive({
  current: 1,
  size: 10,
  total: 0
})

const form = reactive({
  username: '',
  password: '',
  email: '',
  phone: '',
  address: '',
  latitude: null as number | null,
  longitude: null as number | null,
  status: 1,
  roleCode: 'USER'
})

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在3-20字符之间', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度在6-20字符之间', trigger: 'blur' }
  ],
  email: [
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ]
}

const dialogTitle = computed(() => (isEdit.value ? '编辑用户' : '新增用户'))

// 加载用户列表
const loadUserList = async () => {
  loading.value = true
  try {
    const params = {
      ...queryParams,
      page: pagination.current,
      size: pagination.size
    }
    const response = await getUserList(params)
    if (response.code === 200 && response.data) {
      userList.value = response.data.records || []
      pagination.total = response.data.total || 0
    }
  } catch (error: any) {
    ElMessage.error(error.message || '加载用户列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.current = 1
  loadUserList()
}

// 重置
const handleReset = () => {
  queryParams.username = ''
  queryParams.email = ''
  queryParams.status = undefined
  handleSearch()
}

// 新增用户
const handleAdd = () => {
  isEdit.value = false
  currentUserId.value = null
  resetForm()
  dialogVisible.value = true
}

// 编辑用户
const handleEdit = (row: User) => {
  isEdit.value = true
  currentUserId.value = row.id
  form.username = row.username
  form.email = row.email || ''
  form.phone = row.phone || ''
  form.address = row.address || ''
  form.latitude = row.latitude || null
  form.longitude = row.longitude || null
  form.status = row.status
  form.password = ''
  dialogVisible.value = true
}

// 编辑角色
const handleEditRoles = (row: User) => {
  currentUserId.value = row.id
  selectedRoles.value = row.roles || []
  roleDialogVisible.value = true
}

// 切换状态
const handleToggleStatus = async (row: User) => {
  const newStatus = row.status === 1 ? 0 : 1
  const action = newStatus === 1 ? '启用' : '禁用'
  
  try {
    await ElMessageBox.confirm(`确定要${action}用户 "${row.username}" 吗？`, '提示', {
      type: 'warning'
    })
    
    submitting.value = true
    const response = await updateUserStatus(row.id, newStatus)
    if (response.code === 200) {
      ElMessage.success(`${action}成功`)
      loadUserList()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || `${action}失败`)
    }
  } finally {
    submitting.value = false
  }
}

// 删除用户
const handleDelete = async (row: User) => {
  try {
    await ElMessageBox.confirm(`确定要删除用户 "${row.username}" 吗？`, '提示', {
      type: 'warning'
    })
    
    submitting.value = true
    const response = await deleteUser(row.id)
    if (response.code === 200) {
      ElMessage.success('删除成功')
      loadUserList()
    }
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败')
    }
  } finally {
    submitting.value = false
  }
}

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        if (isEdit.value && currentUserId.value) {
          // 更新用户
          const updateData: UserUpdateRequest = {
            email: form.email,
            phone: form.phone,
            address: form.address || undefined,
            latitude: form.latitude || undefined,
            longitude: form.longitude || undefined,
            status: form.status
          }
          if (form.password) {
            updateData.password = form.password
          }
          const response = await updateUser(currentUserId.value, updateData)
          if (response.code === 200) {
            ElMessage.success('更新成功')
            dialogVisible.value = false
            loadUserList()
          }
        } else {
          // 创建用户
          const createData: UserCreateRequest = {
            username: form.username,
            password: form.password,
            email: form.email,
            phone: form.phone,
            address: form.address || undefined,
            latitude: form.latitude || undefined,
            longitude: form.longitude || undefined,
            status: form.status,
            roleCode: form.roleCode
          }
          const response = await createUser(createData)
          if (response.code === 200) {
            ElMessage.success('创建成功')
            dialogVisible.value = false
            loadUserList()
          }
        }
      } catch (error: any) {
        ElMessage.error(error.message || '操作失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

// 提交角色
const handleRoleSubmit = async () => {
  if (!currentUserId.value) return
  
  submitting.value = true
  try {
    const response = await updateUserRoles(currentUserId.value, selectedRoles.value)
    if (response.code === 200) {
      ElMessage.success('角色更新成功')
      roleDialogVisible.value = false
      loadUserList()
    }
  } catch (error: any) {
    ElMessage.error(error.message || '更新失败')
  } finally {
    submitting.value = false
  }
}

// 重置表单
const resetForm = () => {
  form.username = ''
  form.password = ''
  form.email = ''
  form.phone = ''
  form.address = ''
  form.latitude = null
  form.longitude = null
  form.status = 1
  form.roleCode = 'USER'
  formRef.value?.clearValidate()
}

// 关闭对话框
const handleDialogClose = () => {
  resetForm()
}

// 分页大小改变
const handleSizeChange = (size: number) => {
  pagination.size = size
  pagination.current = 1
  loadUserList()
}

// 页码改变
const handlePageChange = (page: number) => {
  pagination.current = page
  loadUserList()
}

onMounted(() => {
  loadUserList()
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
  display: flex;
  justify-content: flex-start;
}
</style>

