<template>
  <div class="search-results-page">
    <!-- 顶部导航栏 -->
    <AppHeader />
    
    <div class="container">
      <!-- 搜索结果头部 -->
      <div class="search-header">
        <h1>搜索结果</h1>
        <div class="search-info">
          <span v-if="searchKeyword">搜索关键词：<strong>{{ searchKeyword }}</strong></span>
          <span class="result-count">共找到 {{ total }} 件商品</span>
        </div>
      </div>

      <!-- 搜索栏 -->
      <div class="search-bar">
        <el-input
          v-model="keyword"
          placeholder="搜索商品名称"
          size="large"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
          </template>
        </el-input>
      </div>

      <!-- 筛选和排序 -->
      <div class="filter-bar">
        <div class="filter-left">
          <el-select
            v-model="filters.category"
            placeholder="选择分类"
            clearable
            @change="handleFilterChange"
          >
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
          
          <el-select
            v-model="filters.priceRange"
            placeholder="价格区间"
            clearable
            @change="handleFilterChange"
          >
            <el-option label="0-50元" value="0-50" />
            <el-option label="50-100元" value="50-100" />
            <el-option label="100-200元" value="100-200" />
            <el-option label="200-500元" value="200-500" />
            <el-option label="500元以上" value="500+" />
          </el-select>
        </div>
        
        <div class="filter-right">
          <el-select
            v-model="filters.sort"
            placeholder="排序方式"
            @change="handleFilterChange"
          >
            <el-option label="默认排序" value="default" />
            <el-option label="价格从低到高" value="price_asc" />
            <el-option label="价格从高到低" value="price_desc" />
            <el-option label="销量从高到低" value="sales_desc" />
            <el-option label="最新上架" value="created_desc" />
          </el-select>
        </div>
      </div>

      <!-- 商品列表 -->
      <div class="products-container" v-loading="loading">
        <div v-if="products.length > 0" class="products-grid">
          <div
            v-for="product in products"
            :key="product.id"
            class="product-card"
            @click="goToProduct(product.id)"
          >
            <div class="product-image">
              <img :src="product.main_image" :alt="product.name" />
              <div class="product-badge" v-if="product.original_price && product.price < product.original_price">
                <span class="discount">特价</span>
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
                <span class="sales">已售{{ formatSales(product.sales) }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-if="!loading && products.length === 0" class="empty-state">
          <el-empty description="没有找到相关商品">
            <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
          </el-empty>
        </div>

        <!-- 分页 -->
        <div class="pagination-container" v-if="total > 0">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[12, 24, 48]"
            :total="total"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import productApi from '@/api/product'
import AppHeader from '@/components/Layout/AppHeader.vue'

const router = useRouter()
const route = useRoute()

// 响应式数据
const loading = ref(false)
const products = ref([])
const categories = ref([])
const keyword = ref('')
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)

// 筛选条件
const filters = reactive({
  category: '',
  priceRange: '',
  sort: 'default'
})

// 获取商品分类
const getCategories = async () => {
  try {
    const response = await productApi.getCategories()
    categories.value = response.results || response
  } catch (error) {
    console.error('获取分类失败:', error)
  }
}

// 搜索商品
const searchProducts = async () => {
  loading.value = true
  try {
    const params = {
      search: searchKeyword.value,
      page: currentPage.value,
      page_size: pageSize.value,
      ...filters
    }
    
    // 处理价格区间
    if (filters.priceRange) {
      const [min, max] = filters.priceRange.split('-')
      if (max === '+') {
        params.price_min = min
      } else {
        params.price_min = min
        params.price_max = max
      }
    }
    
    // 清理空值参数
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === null || params[key] === undefined) {
        delete params[key]
      }
    })

    const response = await productApi.getProducts(params)
    products.value = response.results || response.data || []
    total.value = response.count || response.total || 0
  } catch (error) {
    console.error('搜索商品失败:', error)
    ElMessage.error('搜索商品失败')
  } finally {
    loading.value = false
  }
}

// 处理搜索
const handleSearch = () => {
  if (!keyword.value.trim()) {
    ElMessage.warning('请输入搜索关键词')
    return
  }
  
  searchKeyword.value = keyword.value
  currentPage.value = 1
  
  // 更新URL
  router.push({
    path: '/search',
    query: { q: keyword.value }
  })
  
  searchProducts()
}

// 筛选条件变化处理
const handleFilterChange = () => {
  currentPage.value = 1
  searchProducts()
}

// 分页大小变化处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  searchProducts()
}

// 当前页变化处理
const handleCurrentChange = (page) => {
  currentPage.value = page
  searchProducts()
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

// 监听路由变化
watch(() => route.query.q, (newKeyword) => {
  if (newKeyword) {
    keyword.value = newKeyword
    searchKeyword.value = newKeyword
    searchProducts()
  }
})

// 组件挂载时初始化
onMounted(() => {
  getCategories()
  
  // 从URL参数获取搜索关键词
  if (route.query.q) {
    keyword.value = route.query.q
    searchKeyword.value = route.query.q
    searchProducts()
  }
})
</script>

<style scoped>
.search-results-page {
  min-height: 100vh;
  background: #f8f9fa;
}

.search-results-page .container {
  padding-top: 20px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.search-header {
  margin-bottom: 30px;
}

.search-header h1 {
  font-size: 2rem;
  color: #2c3e50;
  margin-bottom: 10px;
}

.search-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #7f8c8d;
}

.search-bar {
  margin-bottom: 30px;
}

.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.filter-left {
  display: flex;
  gap: 15px;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 30px;
  margin-bottom: 40px;
}

.product-card {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 8px 30px rgba(0,0,0,0.1);
  transition: all 0.4s ease;
  cursor: pointer;
}

.product-card:hover {
  transform: translateY(-10px);
  box-shadow: 0 15px 40px rgba(0,0,0,0.2);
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
  transition: transform 0.4s ease;
}

.product-card:hover .product-image img {
  transform: scale(1.1);
}

.product-badge {
  position: absolute;
  top: 15px;
  right: 15px;
  z-index: 2;
}

.discount {
  background: linear-gradient(45deg, #ff4757, #ff6b7a);
  color: white;
  padding: 6px 12px;
  border-radius: 15px;
  font-size: 0.8rem;
  font-weight: bold;
  box-shadow: 0 2px 8px rgba(255, 71, 87, 0.4);
}

.product-info {
  padding: 25px 20px;
}

.product-name {
  font-size: 1.1rem;
  margin-bottom: 8px;
  color: #2c3e50;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  line-height: 1.4;
}

.product-category {
  font-size: 0.9rem;
  color: #7f8c8d;
  margin-bottom: 12px;
}

.product-price {
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.current-price {
  font-size: 1.4rem;
  font-weight: bold;
  color: #e74c3c;
}

.original-price {
  font-size: 1rem;
  color: #bdc3c7;
  text-decoration: line-through;
}

.product-stats {
  font-size: 0.9rem;
  color: #7f8c8d;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 40px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .search-info {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .filter-bar {
    flex-direction: column;
    gap: 15px;
  }
  
  .filter-left {
    width: 100%;
    flex-wrap: wrap;
  }
  
  .products-grid {
    grid-template-columns: 1fr;
  }
}
</style>
