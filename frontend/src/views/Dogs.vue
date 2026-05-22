<template>
  <div class="pets-page page-shell">
    <el-header class="pets-header">
      <div class="header-content">
        <el-page-header @back="$router.push('/user/home')" title="返回">
          <template #content>
            <span class="page-header-title">我的宠物</span>
          </template>
        </el-page-header>
        <el-button type="primary" @click="$router.push('/user/home')">返回用户中心</el-button>
      </div>
    </el-header>

    <div class="pets-body">
      <el-card class="pets-card" shadow="never">
        <template #header>
          <div class="card-toolbar">
            <h3>{{ petKind === 'cat' ? '猫咪列表' : '犬只列表' }}</h3>
            <el-button type="primary" @click="goRegister">
              {{ petKind === 'cat' ? '注册新猫只' : '注册新犬只' }}
            </el-button>
          </div>
        </template>

        <div class="pet-kind-section">
          <span class="pet-kind-label">动物类型</span>
          <div class="pet-kind-row">
            <div
              class="pet-kind-chip"
              :class="{ active: petKind === 'dog' }"
              @click="switchKind('dog')"
            >
              <span class="pet-kind-icon">🐕</span>
              <span class="pet-kind-text">狗狗</span>
            </div>
            <div
              class="pet-kind-chip"
              :class="{ active: petKind === 'cat' }"
              @click="switchKind('cat')"
            >
              <span class="pet-kind-icon">🐈</span>
              <span class="pet-kind-text">猫咪</span>
            </div>
          </div>
        </div>

        <div class="list-scroll" v-loading="loading">
          <el-empty
            v-if="!petList.length && !loading"
            :description="petKind === 'cat' ? '暂无猫咪档案，先去注册一只吧' : '暂无犬只档案，先去注册一只吧'"
          >
            <el-button type="primary" @click="goRegister">去注册</el-button>
          </el-empty>

          <div v-else class="pet-grid">
            <el-card
              v-for="pet in petList"
              :key="pet.id"
              class="pet-item-card"
              shadow="hover"
            >
              <div class="pet-item-body">
                <div class="pet-media">
                  <template v-if="getPetImages(pet).length">
                    <span v-if="getPetImages(pet).length > 1" class="photo-count">
                      {{ getPetImages(pet).length }} 张注册照
                    </span>
                    <el-carousel
                      v-if="getPetImages(pet).length > 1"
                      :ref="(el) => setCarouselRef(pet.id, el)"
                      height="160px"
                      indicator-position="none"
                      arrow="hover"
                      :autoplay="false"
                    >
                      <el-carousel-item
                        v-for="(imgUrl, idx) in getPetImages(pet)"
                        :key="idx"
                      >
                        <el-image
                          :src="imgUrl"
                          fit="contain"
                          class="pet-image"
                          :preview-src-list="getPetImages(pet)"
                          :initial-index="idx"
                          preview-teleported
                        />
                      </el-carousel-item>
                    </el-carousel>
                    <el-image
                      v-else
                      :src="getPetImages(pet)[0]"
                      fit="contain"
                      class="pet-image single"
                      :preview-src-list="getPetImages(pet)"
                      preview-teleported
                    />
                  </template>
                  <div v-else class="thumb-placeholder">
                    {{ petKind === 'cat' ? '🐱' : '🐕' }}
                  </div>
                </div>

                <div class="pet-info">
                  <div class="pet-info-title">
                    {{ pet.name || '未命名' }}
                    <el-tag v-if="pet.status === 'LOST'" type="danger" size="small">走失</el-tag>
                    <el-tag v-else-if="pet.status === 'ACTIVE'" type="success" size="small">在家</el-tag>
                  </div>
                  <el-descriptions :column="1" size="small" border>
                    <el-descriptions-item :label="petKind === 'cat' ? '猫咪ID' : '犬只ID'">
                      {{ pet.id }}
                    </el-descriptions-item>
                    <el-descriptions-item label="品种">
                      {{ pet.breed || '未知' }}
                    </el-descriptions-item>
                    <el-descriptions-item label="毛色">
                      {{ pet.color || '未知' }}
                    </el-descriptions-item>
                    <el-descriptions-item label="性别">
                      {{ genderText(pet.gender) }}
                    </el-descriptions-item>
                    <el-descriptions-item label="创建时间">
                      {{ formatTime(pet.createdAt) }}
                    </el-descriptions-item>
                  </el-descriptions>
                  <div class="pet-actions">
                    <el-button type="danger" link @click="handleDelete(pet.id)">删除</el-button>
                  </div>
                </div>
              </div>
            </el-card>
          </div>
        </div>

        <div v-if="pagination.total > 0" class="pagination-bar">
          <el-pagination
            v-model:current-page="pagination.current"
            v-model:page-size="pagination.size"
            :total="pagination.total"
            :page-sizes="[5, 10, 20, 50]"
            background
            layout="total, sizes, prev, pager, next, jumper"
            @current-change="loadList"
            @size-change="handleSizeChange"
          />
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, type ComponentPublicInstance } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { CarouselInstance } from 'element-plus'
import { getMyDogs, deleteMyDog, type MyDog } from '@/api/dog'
import { getMyCats, deleteMyCat, type MyCat } from '@/api/cat'
import type { PageResult } from '@/api/user'

type PetKind = 'dog' | 'cat'
type PetItem = MyDog | MyCat

const router = useRouter()
const petKind = ref<PetKind>('dog')
const petList = ref<PetItem[]>([])
const loading = ref(false)

const pagination = reactive({
  current: 1,
  size: 10,
  total: 0
})

const carouselRefs = ref<Record<number, CarouselInstance>>({})

const registerPath = computed(() =>
  petKind.value === 'cat' ? '/user/cat-registration' : '/user/dog-registration'
)

onMounted(() => {
  loadList()
})

function switchKind(kind: PetKind) {
  if (petKind.value === kind) return
  petKind.value = kind
  pagination.current = 1
  petList.value = []
  carouselRefs.value = {}
  loadList()
}

function goRegister() {
  router.push(registerPath.value)
}

async function loadList() {
  loading.value = true
  try {
    const params = { page: pagination.current, size: pagination.size }
    const res =
      petKind.value === 'cat'
        ? await getMyCats(params)
        : await getMyDogs(params)
    if (res.code === 200 && res.data) {
      const data = res.data as PageResult<PetItem>
      petList.value = data.records || []
      pagination.total = data.total ?? 0
      pagination.current = data.current ?? pagination.current
      pagination.size = data.size ?? pagination.size
    }
  } catch (e: any) {
    ElMessage.error(e.message || '加载列表失败')
  } finally {
    loading.value = false
  }
}

function handleSizeChange(size: number) {
  pagination.size = size
  pagination.current = 1
  loadList()
}

async function handleDelete(id: number) {
  const label = petKind.value === 'cat' ? '猫只' : '犬只'
  try {
    await ElMessageBox.confirm(`确定要删除该${label}档案吗？此操作不可恢复。`, '提示', {
      type: 'warning'
    })
    const res =
      petKind.value === 'cat' ? await deleteMyCat(id) : await deleteMyDog(id)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      if (petList.value.length === 1 && pagination.current > 1) {
        pagination.current -= 1
      }
      await loadList()
    }
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.message || '删除失败')
    }
  }
}

function getPetImages(pet: PetItem): string[] {
  if (pet.imagePaths?.length) {
    return pet.imagePaths.map((p) => buildImageUrl(p)).filter(Boolean)
  }
  const one = buildImageUrl(pet.imagePath)
  return one ? [one] : []
}

function buildImageUrl(path?: string) {
  if (!path) return ''
  if (
    path.startsWith('http://') ||
    path.startsWith('https://') ||
    path.startsWith('data:') ||
    path.startsWith('blob:')
  ) {
    return path
  }
  return path.startsWith('/api/v1/') ? path : `/api/v1/${path.replace(/^\//, '')}`
}

function setCarouselRef(petId: number, el: Element | ComponentPublicInstance | null) {
  if (el && 'setActiveItem' in (el as CarouselInstance)) {
    carouselRefs.value[petId] = el as CarouselInstance
  }
}

function genderText(g?: string) {
  const map: Record<string, string> = { MALE: '公', FEMALE: '母', UNKNOWN: '未知' }
  return map[g || ''] || '未知'
}

function formatTime(t?: string) {
  if (!t) return '-'
  return t.replace('T', ' ').slice(0, 19)
}
</script>

<style scoped>
.page-shell {
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #f5f7fa;
}

.pets-header {
  flex: 0 0 auto;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  padding: 0 20px;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  height: 100%;
}

.page-header-title {
  font-size: 18px;
  font-weight: 500;
}

.pets-body {
  flex: 1;
  min-height: 0;
  padding: 16px 20px 20px;
  display: flex;
  flex-direction: column;
}

.pets-card {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  width: 100%;
}

.pets-card :deep(.el-card__body) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  padding: 16px 20px;
}

.card-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-toolbar h3 {
  margin: 0;
  font-size: 16px;
}

.pet-kind-section {
  flex-shrink: 0;
  margin-bottom: 16px;
}

.pet-kind-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 10px;
}

.pet-kind-row {
  display: flex;
  gap: 12px;
  max-width: 360px;
}

.pet-kind-chip {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 10px;
  border: 2px solid #e4e7ed;
  background: #fafafa;
  cursor: pointer;
  transition: all 0.2s;
  user-select: none;
}

.pet-kind-chip.active {
  border-color: #409eff;
  background: #ecf5ff;
}

.pet-kind-chip.active .pet-kind-text {
  color: #409eff;
  font-weight: 600;
}

.pet-kind-icon {
  font-size: 20px;
}

.list-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding-right: 4px;
}

.pet-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.pet-item-card :deep(.el-card__body) {
  padding: 12px;
}

.pet-item-body {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.pet-media {
  position: relative;
  flex: 0 0 38%;
  max-width: 200px;
  min-width: 140px;
}

.photo-count {
  position: absolute;
  top: 6px;
  right: 6px;
  z-index: 2;
  font-size: 11px;
  color: #fff;
  background: rgba(0, 0, 0, 0.45);
  padding: 2px 6px;
  border-radius: 4px;
}

.pet-media :deep(.el-carousel) {
  border-radius: 8px;
  overflow: hidden;
  background: #f5f7fa;
}

.pet-image {
  width: 100%;
  height: 160px;
  background: #f5f7fa;
}

.pet-image :deep(img) {
  object-fit: contain;
}

.pet-image.single {
  display: block;
  border-radius: 8px;
}

.thumb-placeholder {
  width: 100%;
  height: 160px;
  border-radius: 8px;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 48px;
}

.pet-info {
  flex: 1;
  min-width: 0;
}

.pet-info-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.pet-actions {
  margin-top: 8px;
  text-align: right;
}

.pagination-bar {
  flex-shrink: 0;
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 992px) {
  .pet-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .page-shell {
    height: auto;
    min-height: 100vh;
    overflow: auto;
  }

  .pets-body {
    overflow: visible;
  }

  .list-scroll {
    overflow: visible;
  }

  .pet-item-body {
    flex-direction: column;
  }

  .pet-media {
    max-width: none;
    width: 100%;
  }
}
</style>
