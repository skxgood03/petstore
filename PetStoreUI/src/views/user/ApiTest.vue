<template>
  <div class="api-test">
    <h1>API测试页面</h1>
    
    <div class="test-section">
      <h2>轮播图API测试</h2>
      <el-button @click="testBanners" type="primary">测试轮播图API</el-button>
      <pre>{{ bannersResult }}</pre>
    </div>

    <div class="test-section">
      <h2>分类API测试</h2>
      <el-button @click="testCategories" type="primary">测试分类API</el-button>
      <pre>{{ categoriesResult }}</pre>
    </div>

    <div class="test-section">
      <h2>推荐商品API测试</h2>
      <el-button @click="testFeaturedProducts" type="primary">测试推荐商品API</el-button>
      <pre>{{ featuredResult }}</pre>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import productApi from '@/api/product'

const bannersResult = ref('')
const categoriesResult = ref('')
const featuredResult = ref('')

const testBanners = async () => {
  try {
    bannersResult.value = '正在请求...'
    const response = await productApi.getBanners()
    bannersResult.value = JSON.stringify(response, null, 2)
  } catch (error) {
    bannersResult.value = `错误: ${error.message}\n${JSON.stringify(error.response?.data, null, 2)}`
  }
}

const testCategories = async () => {
  try {
    categoriesResult.value = '正在请求...'
    const response = await productApi.getCategories()
    categoriesResult.value = JSON.stringify(response, null, 2)
  } catch (error) {
    categoriesResult.value = `错误: ${error.message}\n${JSON.stringify(error.response?.data, null, 2)}`
  }
}

const testFeaturedProducts = async () => {
  try {
    featuredResult.value = '正在请求...'
    const response = await productApi.getFeaturedProducts()
    featuredResult.value = JSON.stringify(response, null, 2)
  } catch (error) {
    featuredResult.value = `错误: ${error.message}\n${JSON.stringify(error.response?.data, null, 2)}`
  }
}
</script>

<style scoped>
.api-test {
  padding: 20px;
}

.test-section {
  margin-bottom: 30px;
  padding: 20px;
  border: 1px solid #ddd;
  border-radius: 8px;
}

pre {
  background: #f5f5f5;
  padding: 10px;
  border-radius: 4px;
  max-height: 300px;
  overflow-y: auto;
  white-space: pre-wrap;
}
</style>
