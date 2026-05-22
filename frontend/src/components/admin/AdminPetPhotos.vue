<template>
  <div v-if="urls.length" class="admin-pet-photos">
    <el-image
      :src="urls[0]"
      :preview-src-list="urls"
      fit="cover"
      class="thumb"
      preview-teleported
    />
    <span v-if="urls.length > 1" class="count-badge">{{ urls.length }}</span>
  </div>
  <div v-else class="placeholder">无</div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  imagePath?: string
  imagePaths?: string[]
}>()

const resolveImageUrl = (path?: string) => {
  if (!path) return ''
  if (/^(https?:|data:|blob:)/.test(path)) return path
  return path.startsWith('/api/v1/') ? path : `/api/v1/${path.replace(/^\//, '')}`
}

const urls = computed(() => {
  const raw = props.imagePaths?.length ? props.imagePaths : props.imagePath ? [props.imagePath] : []
  return raw.map(resolveImageUrl).filter(Boolean)
})
</script>

<style scoped>
.admin-pet-photos {
  position: relative;
  width: 80px;
  height: 80px;
}

.thumb {
  width: 80px;
  height: 80px;
  border-radius: 4px;
  cursor: zoom-in;
}

.thumb :deep(img) {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 4px;
}

.count-badge {
  position: absolute;
  top: 4px;
  right: 4px;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  line-height: 18px;
  font-size: 11px;
  font-weight: 600;
  color: #fff;
  text-align: center;
  background: rgba(0, 0, 0, 0.65);
  border-radius: 9px;
  pointer-events: none;
  box-sizing: border-box;
}

.placeholder {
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
