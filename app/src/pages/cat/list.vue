<template>
  <view class="redirect-page" />
</template>

<script setup lang="ts">
import { onLoad } from '@dcloudio/uni-app'

const STORAGE_PET_LIST_KIND = 'pet_list_default_kind'

/** 兼容旧入口：跳转到 Tab「宠物」并选中猫猫 */
onLoad(() => {
  try {
    uni.setStorageSync(STORAGE_PET_LIST_KIND, 'cat')
  } catch {
    // ignore
  }
  uni.switchTab({ url: '/pages/dog/list' })
})
</script>

<style scoped>
.redirect-page {
  min-height: 100vh;
  background: #f5f5f5;
}
</style>
