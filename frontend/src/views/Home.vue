<template>
  <div class="home-container">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>快速注册</span>
          </template>
          <p>上传犬只图片或视频，快速注册身份信息</p>
          <el-button type="primary" @click="$router.push('/register')">开始注册</el-button>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>图片搜索</span>
          </template>
          <p>上传图片，快速检索已注册的犬只</p>
          <el-button type="primary" @click="$router.push('/search')">开始搜索</el-button>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>我的犬只</span>
          </template>
          <p>查看和管理已注册的犬只信息</p>
          <el-button type="primary" @click="$router.push('/dogs')">查看列表</el-button>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
</script>

<style scoped>
.home-container {
  padding: 20px;
}

.el-card {
  text-align: center;
  min-height: 200px;
}

.el-card p {
  margin: 20px 0;
  color: #666;
}
</style>

