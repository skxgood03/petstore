<template>
  <div class="enterprise-home">
    <!-- 顶部导航栏 -->
    <AppHeader />

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 企业英雄区域 -->
      <section class="hero-section" v-if="!loading">
        <div class="hero-container">
          <div class="hero-content">
            <div class="hero-text">
              <h1 class="hero-title">专业宠物用品供应商</h1>
              <p class="hero-subtitle">为您的宠物提供优质、安全、可靠的产品与服务</p>
              <div class="hero-stats">
                <div class="stat-item">
                  <div class="stat-number">10000+</div>
                  <div class="stat-label">优质商品</div>
                </div>
                <div class="stat-item">
                  <div class="stat-number">50000+</div>
                  <div class="stat-label">满意客户</div>
                </div>
                <div class="stat-item">
                  <div class="stat-number">99.9%</div>
                  <div class="stat-label">服务满意度</div>
                </div>
              </div>
              <div class="hero-actions">
                <el-button type="primary" size="large" class="cta-button">
                  <i class="el-icon-shopping-cart-2"></i>
                  立即购买
                </el-button>
                <el-button size="large" class="secondary-button">
                  <i class="el-icon-phone"></i>
                  联系我们
                </el-button>
              </div>
            </div>
            <div class="hero-visual">
              <div class="hero-carousel">
                <el-carousel
                  height="400px"
                  :interval="5000"
                  arrow="hover"
                  indicator-position="none"
                >
                  <el-carousel-item v-for="banner in banners" :key="banner.id">
                    <div class="carousel-item" :style="{ backgroundImage: `url(${banner.image})` }">
                      <div class="carousel-overlay"></div>
                    </div>
                  </el-carousel-item>
                </el-carousel>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 服务特色区域 -->
      <section class="features-section">
        <div class="section-container">
          <div class="section-header">
            <h2 class="section-title">我们的服务优势</h2>
            <p class="section-subtitle">专业团队，品质保证，为您提供全方位的宠物用品解决方案</p>
          </div>
          <div class="features-grid">
            <div class="feature-card">
              <div class="feature-icon">
                <i class="el-icon-medal"></i>
              </div>
              <h3 class="feature-title">品质保证</h3>
              <p class="feature-desc">严格的质量控制体系，确保每一件商品都符合最高标准</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">
                <i class="el-icon-truck"></i>
              </div>
              <h3 class="feature-title">快速配送</h3>
              <p class="feature-desc">全国范围内快速配送，24小时内发货，让您的宠物尽快享受</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">
                <i class="el-icon-service"></i>
              </div>
              <h3 class="feature-title">专业服务</h3>
              <p class="feature-desc">专业的客服团队，7×24小时在线服务，解答您的任何疑问</p>
            </div>
            <div class="feature-card">
              <div class="feature-icon">
                <i class="el-icon-shield"></i>
              </div>
              <h3 class="feature-title">售后保障</h3>
              <p class="feature-desc">完善的售后服务体系，30天无理由退换，让您购买无忧</p>
            </div>
          </div>
        </div>
      </section>

      <!-- 产品分类区域 -->
      <section class="categories-section" v-if="categoriesTree.length > 0">
        <div class="section-container">
          <div class="section-header">
            <h2 class="section-title">产品分类</h2>
            <p class="section-subtitle">丰富的产品线，满足您宠物的各种需求</p>
          </div>
          <div class="categories-grid">
            <div 
              v-for="category in categoriesTree.slice(0, 8)" 
              :key="category.id"
              class="category-card"
              @click="goToCategory(category.id)"
            >
              <div class="category-icon">
                <i class="el-icon-goods"></i>
              </div>
              <div class="category-info">
                <h3 class="category-name">{{ category.name }}</h3>
                <p class="category-count" v-if="category.product_count">
                  {{ category.product_count }} 件商品
                </p>
                <div class="category-subcategories" v-if="category.children && category.children.length">
                  <span 
                    v-for="sub in category.children.slice(0, 3)" 
                    :key="sub.id"
                    class="subcategory-tag"
                    @click.stop="goToCategory(sub.id)"
                  >
                    {{ sub.name }}
                  </span>
                  <span v-if="category.children.length > 3" class="more-subcategories">
                    +{{ category.children.length - 3 }}
                  </span>
                </div>
              </div>
              <div class="category-arrow">
                <i class="el-icon-arrow-right"></i>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 推荐商品区域 -->
      <section class="products-section" v-if="!loading && featuredProducts.length > 0">
        <div class="section-container">
          <div class="section-header">
            <h2 class="section-title">热门推荐</h2>
            <p class="section-subtitle">精选优质商品，深受客户喜爱</p>
          </div>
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
                  <span class="discount-badge">特价</span>
                </div>
              </div>
              <div class="product-info">
                <h3 class="product-name">{{ product.name }}</h3>
                <div class="product-category">{{ product.category_name }}</div>
                <div class="product-price">
                  <span class="current-price">¥{{ product.price }}</span>
                  <span v-if="product.original_price && product.price < product.original_price" 
                        class="original-price">¥{{ product.original_price }}</span>
                </div>
                <div class="product-stats">
                  <div class="sales">
                    <i class="el-icon-shopping-bag-2"></i>
                    <span>已售 {{ formatSales(product.sales_count) }}</span>
                  </div>
                  <div class="product-rating" v-if="product.rating">
                    <i class="el-icon-star-on"></i>
                    <span>{{ product.rating }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 企业信息区域 -->
      <section class="company-section">
        <div class="section-container">
          <div class="company-content">
            <div class="company-info">
              <h2 class="company-title">关于我们</h2>
              <p class="company-desc">
                我们是一家专业的宠物用品供应商，致力于为广大宠物主人提供优质、安全、可靠的宠物用品。
                凭借多年的行业经验和专业团队，我们已成为行业内的知名品牌。
              </p>
              <div class="company-features">
                <div class="company-feature">
                  <i class="el-icon-trophy"></i>
                  <span>行业领先品牌</span>
                </div>
                <div class="company-feature">
                  <i class="el-icon-check"></i>
                  <span>ISO质量认证</span>
                </div>
                <div class="company-feature">
                  <i class="el-icon-star-on"></i>
                  <span>5星级服务</span>
                </div>
              </div>
            </div>
            <div class="company-stats">
              <div class="stat-card">
                <div class="stat-icon">
                  <i class="el-icon-office-building"></i>
                </div>
                <div class="stat-content">
                  <div class="stat-number">15+</div>
                  <div class="stat-label">年行业经验</div>
                </div>
              </div>
              <div class="stat-card">
                <div class="stat-icon">
                  <i class="el-icon-user"></i>
                </div>
                <div class="stat-content">
                  <div class="stat-number">100+</div>
                  <div class="stat-label">专业团队</div>
                </div>
              </div>
              <div class="stat-card">
                <div class="stat-icon">
                  <i class="el-icon-location"></i>
                </div>
                <div class="stat-content">
                  <div class="stat-number">300+</div>
                  <div class="stat-label">服务城市</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-section">
        <div class="loading-container">
          <el-skeleton :rows="5" animated />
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

const banners = ref([
  {
    id: 1,
    image: 'https://images.unsplash.com/photo-1601758228041-f3b2795255f1?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80',
    title: '专业宠物用品',
    description: '为您的宠物提供最好的'
  },
  {
    id: 2,
    image: 'https://images.unsplash.com/photo-1583337130417-3346a1be7dee?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80',
    title: '品质保证',
    description: '严格质量控制'
  },
  {
    id: 3,
    image: 'https://images.unsplash.com/photo-1548199973-03cce0bbc87b?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80',
    title: '快速配送',
    description: '全国范围配送'
  }
])

const featuredProducts = ref([])
const loading = ref(false)
const categoriesTree = ref([])

// 构建分类树结构
const buildCategoryTree = (categories) => {
  const categoryMap = new Map()
  const rootCategories = []

  // 创建分类映射
  categories.forEach(category => {
    categoryMap.set(category.id, { ...category, children: [] })
  })

  // 构建树形结构
  categories.forEach(category => {
    const categoryNode = categoryMap.get(category.id)
    if (category.parent) {
      const parent = categoryMap.get(category.parent)
      if (parent) {
        parent.children.push(categoryNode)
      }
    } else {
      rootCategories.push(categoryNode)
    }
  })

  return rootCategories
}

// 获取分类树
const getCategoriesTree = async () => {
  try {
    const response = await productApi.getCategories()
    const categories = response.results || response || []
    categoriesTree.value = buildCategoryTree(categories)
  } catch (error) {
    console.error('获取分类失败:', error)
  }
}

// 获取推荐商品
const getFeaturedProducts = async () => {
  try {
    const response = await productApi.getFeaturedProducts()
    featuredProducts.value = response.results || response || []
  } catch (error) {
    console.error('获取推荐商品失败:', error)
  }
}

// 跳转到分类页面
const goToCategory = (categoryId) => {
  router.push({ name: 'ProductList', query: { category: categoryId } })
}

// 跳转到商品详情
const goToProduct = (productId) => {
  router.push({ name: 'ProductDetail', params: { id: productId } })
}

// 格式化销量
const formatSales = (sales) => {
  if (!sales) return '0'
  if (sales >= 10000) {
    return Math.floor(sales / 10000) + '万+'
  } else if (sales >= 1000) {
    return Math.floor(sales / 1000) + 'k+'
  }
  return sales.toString()
}

// 初始化数据
const initData = async () => {
  loading.value = true
  try {
    await Promise.all([
      getCategoriesTree(),
      getFeaturedProducts()
    ])
  } catch (error) {
    console.error('初始化数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  initData()
})
</script>

<style scoped>
/* 企业风格全局样式 */
.enterprise-home {
  min-height: 100vh;
  background: #f8fafc;
}

.main-content {
  padding-top: 0;
}

.section-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.section-header {
  text-align: center;
  margin-bottom: 48px;
}

.section-title {
  font-size: 2.25rem;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 12px;
  line-height: 1.2;
}

.section-subtitle {
  font-size: 1.125rem;
  color: #64748b;
  max-width: 600px;
  margin: 0 auto;
  line-height: 1.6;
}

/* 英雄区域 */
.hero-section {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
  color: white;
  padding: 80px 0;
  position: relative;
  overflow: hidden;
}

.hero-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M 10 0 L 0 0 0 10" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="1"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)"/></svg>');
  opacity: 0.3;
}

.hero-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  position: relative;
  z-index: 1;
}

.hero-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
}

.hero-title {
  font-size: 3.5rem;
  font-weight: 800;
  margin-bottom: 20px;
  line-height: 1.1;
  background: linear-gradient(135deg, #ffffff, #e2e8f0);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-subtitle {
  font-size: 1.25rem;
  margin-bottom: 40px;
  opacity: 0.9;
  line-height: 1.6;
}

.hero-stats {
  display: flex;
  gap: 40px;
  margin-bottom: 40px;
}

.stat-item {
  text-align: center;
}

.stat-number {
  font-size: 2rem;
  font-weight: 700;
  color: #fbbf24;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 0.875rem;
  opacity: 0.8;
}

.hero-actions {
  display: flex;
  gap: 16px;
}

.cta-button {
  background: linear-gradient(135deg, #f59e0b, #d97706);
  border: none;
  padding: 16px 32px;
  font-size: 1.125rem;
  font-weight: 600;
  border-radius: 8px;
  box-shadow: 0 4px 14px rgba(245, 158, 11, 0.4);
  transition: all 0.3s ease;
}

.cta-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(245, 158, 11, 0.5);
}

.secondary-button {
  background: rgba(255, 255, 255, 0.1);
  border: 2px solid rgba(255, 255, 255, 0.3);
  color: white;
  padding: 14px 30px;
  font-size: 1.125rem;
  font-weight: 600;
  border-radius: 8px;
  backdrop-filter: blur(10px);
  transition: all 0.3s ease;
}

.secondary-button:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
  transform: translateY(-2px);
}

.hero-visual {
  position: relative;
}

.hero-carousel {
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
}

.carousel-item {
  height: 400px;
  background-size: cover;
  background-position: center;
  position: relative;
}

.carousel-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(30, 64, 175, 0.3), rgba(59, 130, 246, 0.1));
}

/* 服务特色区域 */
.features-section {
  padding: 80px 0;
  background: white;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 32px;
}

.feature-card {
  background: white;
  padding: 40px 32px;
  border-radius: 16px;
  text-align: center;
  border: 1px solid #e2e8f0;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(135deg, #3b82f6, #1e40af);
  transform: scaleX(0);
  transition: transform 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  border-color: #3b82f6;
}

.feature-card:hover::before {
  transform: scaleX(1);
}

.feature-icon {
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, #dbeafe, #bfdbfe);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 24px;
  transition: all 0.3s ease;
}

.feature-icon i {
  font-size: 2rem;
  color: #3b82f6;
}

.feature-card:hover .feature-icon {
  background: linear-gradient(135deg, #3b82f6, #1e40af);
}

.feature-card:hover .feature-icon i {
  color: white;
}

.feature-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 16px;
}

.feature-desc {
  color: #64748b;
  line-height: 1.6;
  margin: 0;
}

/* 产品分类区域 */
.categories-section {
  padding: 80px 0;
  background: #f8fafc;
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
}

.category-card {
  background: white;
  padding: 32px;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 20px;
}

.category-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
  border-color: #3b82f6;
}

.category-icon {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #dbeafe, #bfdbfe);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.category-icon i {
  font-size: 1.5rem;
  color: #3b82f6;
}

.category-info {
  flex: 1;
}

.category-name {
  font-size: 1.25rem;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 8px;
}

.category-count {
  color: #64748b;
  font-size: 0.875rem;
  margin-bottom: 12px;
}

.category-subcategories {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.subcategory-tag {
  background: #f1f5f9;
  color: #475569;
  padding: 4px 8px;
  border-radius: 6px;
  font-size: 0.75rem;
  transition: all 0.2s ease;
}

.subcategory-tag:hover {
  background: #e2e8f0;
  color: #334155;
}

.more-subcategories {
  background: #e2e8f0;
  color: #64748b;
  padding: 4px 8px;
  border-radius: 6px;
  font-size: 0.75rem;
}

.category-arrow {
  color: #94a3b8;
  transition: all 0.3s ease;
}

.category-card:hover .category-arrow {
  color: #3b82f6;
  transform: translateX(4px);
}

/* 推荐商品区域 */
.products-section {
  padding: 80px 0;
  background: white;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 32px;
}

.product-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  border: 1px solid #e2e8f0;
  transition: all 0.3s ease;
  cursor: pointer;
}

.product-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  border-color: #3b82f6;
}

.product-image {
  position: relative;
  height: 220px;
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
  top: 12px;
  right: 12px;
  z-index: 2;
}

.discount-badge {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: white;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
}

.product-info {
  padding: 24px;
}

.product-name {
  font-size: 1.125rem;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 8px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-category {
  color: #64748b;
  font-size: 0.875rem;
  margin-bottom: 12px;
}

.product-price {
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.current-price {
  font-size: 1.5rem;
  font-weight: 700;
  color: #ef4444;
}

.original-price {
  font-size: 1rem;
  color: #94a3b8;
  text-decoration: line-through;
}

.product-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.875rem;
  color: #64748b;
}

.sales {
  display: flex;
  align-items: center;
  gap: 4px;
}

.product-rating {
  display: flex;
  align-items: center;
  gap: 4px;
}

.product-rating i {
  color: #fbbf24;
}

/* 企业信息区域 */
.company-section {
  padding: 80px 0;
  background: linear-gradient(135deg, #f8fafc, #e2e8f0);
}

.company-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
}

.company-title {
  font-size: 2.5rem;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 24px;
}

.company-desc {
  font-size: 1.125rem;
  color: #475569;
  line-height: 1.7;
  margin-bottom: 32px;
}

.company-features {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.company-feature {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 1rem;
  color: #334155;
}

.company-feature i {
  color: #3b82f6;
  font-size: 1.25rem;
}

.company-stats {
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
}

.stat-card {
  background: white;
  padding: 32px;
  border-radius: 16px;
  border: 1px solid #e2e8f0;
  display: flex;
  align-items: center;
  gap: 20px;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
}

.stat-icon {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #dbeafe, #bfdbfe);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-icon i {
  font-size: 1.5rem;
  color: #3b82f6;
}

.stat-content .stat-number {
  font-size: 2rem;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 4px;
}

.stat-content .stat-label {
  color: #64748b;
  font-size: 0.875rem;
}

/* 加载状态 */
.loading-section {
  padding: 80px 0;
  background: white;
}

.loading-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .hero-content {
    grid-template-columns: 1fr;
    gap: 40px;
    text-align: center;
  }
  
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-stats {
    justify-content: center;
  }
  
  .company-content {
    grid-template-columns: 1fr;
    gap: 40px;
  }
  
  .features-grid {
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  }
  
  .categories-grid {
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  }
}

@media (max-width: 768px) {
  .section-title {
    font-size: 1.875rem;
  }
  
  .hero-title {
    font-size: 2rem;
  }
  
  .hero-stats {
    flex-direction: column;
    gap: 20px;
  }
  
  .hero-actions {
    flex-direction: column;
    align-items: center;
  }
  
  .features-grid {
    grid-template-columns: 1fr;
  }
  
  .categories-grid {
    grid-template-columns: 1fr;
  }
  
  .products-grid {
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  }
  
  .category-card {
    flex-direction: column;
    text-align: center;
  }
}

@media (max-width: 480px) {
  .section-container {
    padding: 0 16px;
  }
  
  .hero-section {
    padding: 60px 0;
  }
  
  .hero-title {
    font-size: 1.75rem;
  }
  
  .section-title {
    font-size: 1.5rem;
  }
  
  .products-grid {
    grid-template-columns: 1fr;
  }
  
  .feature-card {
    padding: 32px 24px;
  }
}
</style>
