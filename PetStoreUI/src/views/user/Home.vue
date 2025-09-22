<template>
  <div class="home">
    <!-- 顶部导航栏 -->
    <AppHeader />

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-container">
        <el-loading text="正在加载首页数据..." element-loading-background="rgba(0, 0, 0, 0.8)">
          <div style="height: 400px;"></div>
        </el-loading>
      </div>

      <!-- 轮播图 -->
      <div v-if="!loading && banners.length > 0" class="banner-section">
        <el-carousel height="500px" class="banner-carousel" indicator-position="outside">
          <el-carousel-item v-for="banner in banners" :key="banner.id">
            <div class="banner-item" :style="{ backgroundImage: `url(${banner.image})` }">
              <div class="banner-overlay">
                <div class="banner-content">
                  <h1 class="banner-title">{{ banner.title }}</h1>
                  <el-button 
                    type="primary" 
                    size="large" 
                    v-if="banner.link_url" 
                    @click="handleBannerClick(banner.link_url)"
                    class="banner-btn"
                  >
                    立即查看
                  </el-button>
                </div>
              </div>
            </div>
          </el-carousel-item>
        </el-carousel>
      </div>


      <!-- 推荐商品 -->
      <div v-if="!loading && featuredProducts.length > 0" class="section featured-section">
        <div class="container">
          <h2 class="section-title">
            <i class="el-icon-star-on"></i>
            热门推荐
          </h2>
          <div class="products-grid">
            <div 
              v-for="product in featuredProducts.slice(0, 8)" 
              :key="product.id"
              class="product-card"
              @click="goToProduct(product.id)"
            >
              <div class="product-image">
                <img :src="product.main_image" :alt="product.name" />
                <div class="product-badge" v-if="product.original_price && product.price < product.original_price">
                  <span class="discount">特价</span>
                </div>
                <div class="product-overlay">
                  <el-button type="primary" size="small" class="quick-view-btn">
                    查看详情
                  </el-button>
                </div>
              </div>
              <div class="product-info">
                <h3 class="product-name" :title="product.name">{{ product.name }}</h3>
                <div class="product-category">{{ product.category_name }}</div>
                <div class="product-price">
                  <span class="current-price">¥{{ product.price }}</span>
                  <span class="original-price" v-if="product.original_price && product.price < product.original_price">
                    ¥{{ product.original_price }}
                  </span>
                </div>
                <div class="product-stats">
                  <span class="sales">
                    <i class="el-icon-shopping-cart-2"></i>
                    已售{{ formatSales(product.sales) }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import productApi from '@/api/product'
import AppHeader from '@/components/Layout/AppHeader.vue'

const router = useRouter()

const banners = ref([])
const featuredProducts = ref([])
const loading = ref(false)

// 获取轮播图
const getBanners = async () => {
  try {
    console.log('开始获取轮播图...')
    const response = await productApi.getBanners()
    console.log('轮播图数据:', response)
    banners.value = response.results || response
  } catch (error) {
    console.error('获取轮播图失败:', error)
  }
}


// 获取推荐商品
const getFeaturedProducts = async () => {
  try {
    console.log('开始获取推荐商品...')
    const response = await productApi.getFeaturedProducts()
    console.log('推荐商品数据:', response)
    featuredProducts.value = response.results || response
  } catch (error) {
    console.error('获取推荐商品失败:', error)
  }
}

// 处理轮播图点击
const handleBannerClick = (url) => {
  if (url) {
    window.open(url, '_blank')
  }
}


// 跳转到商品详情
const goToProduct = (productId) => {
  router.push(`/product/${productId}`)
}

// 格式化销量显示
const formatSales = (sales) => {
  if (sales >= 10000) {
    return Math.floor(sales / 10000) + '万+'
  } else if (sales >= 1000) {
    return Math.floor(sales / 1000) + 'k+'
  }
  return sales
}


// 初始化数据
const initData = async () => {
  loading.value = true
  console.log('开始初始化首页数据...')
  try {
    await Promise.all([
      getBanners(),
      getFeaturedProducts()
    ])
    console.log('首页数据初始化完成')
  } catch (error) {
    console.error('初始化首页数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  initData()
})
</script>

<style scoped>
.home {
  min-height: 100vh;
  background: #ffffff;
}


/* 轮播图样式 */
.banner-section {
  margin: 20px;
}

.banner-carousel {
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.banner-item {
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  position: relative;
  height: 400px;
}

.banner-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
}

.banner-content {
  text-align: center;
  color: white;
}

.banner-title {
  font-size: 2.5rem;
  margin-bottom: 20px;
  font-weight: 600;
}

.banner-btn {
  padding: 12px 24px;
  font-size: 1rem;
  border-radius: 4px;
  background: #409eff;
  border: none;
  color: white;
  font-weight: 500;
  transition: all 0.3s ease;
}

.banner-btn:hover {
  background: #337ecc;
}

/* 区块样式 */
.section {
  padding: 40px 20px;
  margin: 20px;
  background: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.section-title {
  text-align: center;
  font-size: 1.8rem;
  margin-bottom: 30px;
  color: #303133;
  font-weight: 600;
  position: relative;
}

.section-title i {
  margin-right: 8px;
  color: #409eff;
}

.section-title::after {
  content: '';
  position: absolute;
  bottom: -10px;
  left: 50%;
  transform: translateX(-50%);
  width: 60px;
  height: 3px;
  background: #409eff;
  border-radius: 2px;
}


/* 商品网格 */
.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 20px;
}

.product-card {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
  cursor: pointer;
  border: 1px solid #e4e7ed;
}

.product-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #409eff;
}

.product-image {
  position: relative;
  height: 180px;
  overflow: hidden;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.product-card:hover .product-image img {
  transform: scale(1.05);
}

.product-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  z-index: 2;
}

.discount {
  background: #f56c6c;
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 500;
}

.product-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.product-card:hover .product-overlay {
  opacity: 1;
}

.quick-view-btn {
  border-radius: 4px;
  padding: 8px 16px;
  font-size: 0.9rem;
}

.product-info {
  padding: 16px;
}

.product-name {
  font-size: 1rem;
  margin-bottom: 6px;
  color: #303133;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  line-height: 1.4;
}

.product-category {
  font-size: 0.85rem;
  color: #909399;
  margin-bottom: 8px;
}

.product-price {
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.current-price {
  font-size: 1.2rem;
  font-weight: 600;
  color: #f56c6c;
}

.original-price {
  font-size: 0.9rem;
  color: #c0c4cc;
  text-decoration: line-through;
}

.product-stats {
  display: flex;
  align-items: center;
  font-size: 0.85rem;
  color: #909399;
}

.sales i {
  margin-right: 4px;
  color: #409eff;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .banner-title {
    font-size: 1.8rem;
  }
  
  .section-title {
    font-size: 1.5rem;
  }
  
  .products-grid {
    grid-template-columns: 1fr;
  }
  
  .section {
    margin: 10px;
    padding: 20px 15px;
  }
  
  .banner-section {
    margin: 10px;
  }
  
  .banner-item {
    height: 250px;
  }
}

@media (max-width: 480px) {
  .banner-title {
    font-size: 1.5rem;
  }
  
  .section-title {
    font-size: 1.3rem;
  }
}
</style>
