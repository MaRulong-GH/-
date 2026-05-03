<template>
  <view class="redirect-page" />
</template>

<script setup lang="ts">
import { onLoad } from '@dcloudio/uni-app'

/** 与狗添加页合并为同一页，避免「狗狗/猫猫」切换时整页 redirect 闪动；此处仅兼容旧入口 /pages/cat/add */
onLoad(() => {
  uni.redirectTo({
    url: '/pages/dog/add?kind=cat',
    fail: () => {
      uni.reLaunch({ url: '/pages/dog/add?kind=cat' })
    }
  })
})
</script>

<style scoped>
.redirect-page {
  min-height: 100vh;
  background: #f5f5f5;
}
</style>
