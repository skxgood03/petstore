<template>
  <div class="product-detail-page">
    <!-- 顶部导航栏 -->
    <AppHeader />
    
    <div class="container">
      <!-- 面包屑导航 -->
      <el-breadcrumb separator="/" class="breadcrumb">
        <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
        <el-breadcrumb-item :to="{ path: '/products' }">商品列表</el-breadcrumb-item>
        <el-breadcrumb-item>{{ product.name }}</el-breadcrumb-item>
      </el-breadcrumb>

      <div v-loading="loading" class="product-detail-container">
        <div v-if="product.id" class="product-detail">
          <!-- 商品主要信息 -->
          <div class="product-main">
            <div class="product-images">
              <div class="main-image">
                <img :src="currentImage || '/default-product.jpg'" :alt="product.name" />
              </div>
              <div v-if="product.images && product.images.length > 1" class="image-thumbnails">
                <div
                  v-for="(image, index) in product.images"
                  :key="index"
                  class="thumbnail"
                  :class="{ active: currentImage === image.image }"
                  @click="currentImage = image.image"
                >
                  <img :src="image.image" :alt="`${product.name} ${index + 1}`" />
                </div>
              </div>
            </div>

            <div class="product-info">
              <h1 class="product-title">{{ product.name }}</h1>
              <p class="product-subtitle">{{ product.subtitle }}</p>
              
              <div class="product-price">
                <span class="current-price">¥{{ product.price }}</span>
                <span v-if="product.original_price && product.original_price > product.price" 
                      class="original-price">¥{{ product.original_price }}</span>
              </div>

              <div class="product-stats">
                <div class="stat-item">
                  <span class="label">销量:</span>
                  <span class="value">{{ product.sales || 0 }}</span>
                </div>
                <div class="stat-item">
                  <span class="label">评分:</span>
                  <el-rate
                    v-model="product.rating"
                    disabled
                    show-score
                    text-color="#ff9900"
                    score-template="{value}"
                  />
                </div>
                <div class="stat-item">
                  <span class="label">库存:</span>
                  <span class="value" :class="{ 'low-stock': product.stock < 10 }">
                    {{ product.stock || 0 }}
                  </span>
                </div>
              </div>

              <div class="product-options">
                <div class="quantity-selector">
                  <span class="label">数量:</span>
                  <el-input-number
                    v-model="quantity"
                    :min="1"
                    :max="product.stock || 999"
                    size="large"
                  />
                </div>
              </div>

              <div class="product-actions">
                <el-button
                  type="primary"
                  size="large"
                  :disabled="!product.stock"
                  @click="addToCart"
                  class="add-to-cart-btn"
                >
                  <el-icon><ShoppingCart /></el-icon>
                  加入购物车
                </el-button>
                <el-button
                  type="danger"
                  size="large"
                  :disabled="!product.stock"
                  @click="buyNow"
                  class="buy-now-btn"
                >
                  立即购买
                </el-button>
              </div>
            </div>
          </div>

          <!-- 商品详情标签页 -->
          <div class="product-tabs">
            <el-tabs v-model="activeTab">
              <el-tab-pane label="商品详情" name="detail">
                <div class="product-description">
                  <div v-if="product.description" v-html="product.description"></div>
                  <div v-else class="no-content">暂无详细描述</div>
                </div>
              </el-tab-pane>
              
              <el-tab-pane label="商品参数" name="specs">
                <div class="product-specs">
                  <el-descriptions :column="2" border>
                    <el-descriptions-item v-for="(value, key) in product.specifications" 
                                        :key="key" :label="key">
                      {{ value }}
                    </el-descriptions-item>
                  </el-descriptions>
                  <div v-if="!product.specifications" class="no-content">暂无参数信息</div>
                </div>
              </el-tab-pane>
              
              <el-tab-pane :label="`用户评价(${reviews.length})`" name="reviews">
                <div class="product-reviews">
                  <div v-if="reviews.length > 0" class="reviews-list">
                    <div v-for="review in reviews" :key="review.id" class="review-item">
                      <div class="review-header">
                        <div class="user-info">
                          <span class="username">{{ review.user_name || '匿名用户' }}</span>
                          <el-rate v-model="review.rating" disabled size="small" />
                        </div>
                        <span class="review-date">{{ formatDate(review.created_at) }}</span>
                      </div>
                      <div class="review-content">{{ review.content }}</div>
                    </div>
                  </div>
                  <div v-else class="no-content">暂无评价</div>
                </div>
              </el-tab-pane>
            </el-tabs>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ShoppingCart } from '@element-plus/icons-vue'
import productApi from '@/api/product'
import { useCartStore } from '@/stores/cart'
import AppHeader from '@/components/Layout/AppHeader.vue'

const route = useRoute()
const router = useRouter()
const cartStore = useCartStore()

// 响应式数据
const loading = ref(false)
const product = ref({})
const reviews = ref([])
const quantity = ref(1)
const activeTab = ref('detail')
const currentImage = ref('')

// 计算属性
const productId = computed(() => route.params.id)

// 获取商品详情
const getProductDetail = async () => {
  loading.value = true
  try {
    const response = await productApi.getProductDetail(productId.value)
    product.value = response
    
    // 设置默认显示图片
    if (response.images && response.images.length > 0) {
      currentImage.value = response.images[0].image
    } else if (response.main_image) {
      currentImage.value = response.main_image
    }
    
    // 获取商品评价
    getReviews()
  } catch (error) {
    console.error('获取商品详情失败:', error)
    ElMessage.error('获取商品详情失败')
  } finally {
    loading.value = false
  }
}

// 获取商品评价
const getReviews = async () => {
  try {
    const response = await productApi.getReviews({ product: productId.value })
    reviews.value = response.results || response
  } catch (error) {
    console.error('获取评价失败:', error)
  }
}

// 添加到购物车
const addToCart = async () => {
  try {
    await cartStore.addToCart(productId.value, quantity.value)
    ElMessage.success(`${product.value.name} 已加入购物车`)
  } catch (error) {
    console.error('添加到购物车失败:', error)
    ElMessage.error('添加到购物车失败')
  }
}

// 立即购买
const buyNow = async () => {
  try {
    // 先添加到购物车
    const response = await cartStore.addToCart(productId.value, quantity.value)
    
    // 将新添加的购物车项ID保存到localStorage用于结算
    const cartItemId = response.id || Date.now() // 如果API返回ID就用，否则用时间戳
    localStorage.setItem('selectedCartItems', JSON.stringify([cartItemId]))
    
    ElMessage.success('商品已加入购物车，正在跳转到结算页面')
    router.push('/checkout')
  } catch (error) {
    console.error('购买失败:', error)
    ElMessage.error('购买失败')
  }
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

// 组件挂载时获取数据
onMounted(() => {
  getProductDetail()
})
</script>

<style scoped>
.product-detail-page {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.product-detail-page .container {
  padding-top: 20px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.breadcrumb {
  margin-bottom: 20px;
}

.product-detail-container {
  background: white;
  border-radius: 8px;
  padding: 30px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.product-main {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 40px;
  margin-bottom: 40px;
}

.product-images {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.main-image {
  width: 100%;
  height: 400px;
  border: 1px solid #eee;
  border-radius: 8px;
  overflow: hidden;
}

.main-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-thumbnails {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.thumbnail {
  width: 80px;
  height: 80px;
  border: 2px solid #eee;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
  transition: border-color 0.3s ease;
}

.thumbnail.active {
  border-color: #409eff;
}

.thumbnail img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-info {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.product-title {
  font-size: 24px;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
  line-height: 1.4;
}

.product-subtitle {
  font-size: 16px;
  color: #7f8c8d;
  margin: 0;
  line-height: 1.5;
}

.product-price {
  display: flex;
  align-items: baseline;
  gap: 15px;
}

.current-price {
  font-size: 28px;
  font-weight: 600;
  color: #e74c3c;
}

.original-price {
  font-size: 18px;
  color: #95a5a6;
  text-decoration: line-through;
}

.product-stats {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.stat-item .label {
  font-weight: 500;
  color: #2c3e50;
  min-width: 60px;
}

.stat-item .value {
  color: #27ae60;
}

.stat-item .value.low-stock {
  color: #e74c3c;
}

.product-options {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.quantity-selector {
  display: flex;
  align-items: center;
  gap: 15px;
}

.quantity-selector .label {
  font-weight: 500;
  color: #2c3e50;
}

.product-actions {
  display: flex;
  gap: 15px;
}

.add-to-cart-btn,
.buy-now-btn {
  flex: 1;
  height: 50px;
  font-size: 16px;
}

.product-tabs {
  margin-top: 40px;
}

.product-description,
.product-specs,
.product-reviews {
  padding: 20px 0;
}

.no-content {
  text-align: center;
  color: #7f8c8d;
  padding: 40px 0;
}

.reviews-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.review-item {
  padding: 20px;
  border: 1px solid #eee;
  border-radius: 8px;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.username {
  font-weight: 500;
  color: #2c3e50;
}

.review-date {
  color: #7f8c8d;
  font-size: 14px;
}

.review-content {
  color: #2c3e50;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .product-main {
    grid-template-columns: 1fr;
    gap: 20px;
  }
  
  .main-image {
    height: 300px;
  }
  
  .product-actions {
    flex-direction: column;
  }
  
  .current-price {
    font-size: 24px;
  }
}
</style>
