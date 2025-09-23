<template>
  <div class="product-list-page">
    <!-- 顶部导航栏 -->
    <AppHeader />
    
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="container">
        <h1>商品列表</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>商品列表</el-breadcrumb-item>
        </el-breadcrumb>
      </div>
    </div>

    <div class="container">
      <div class="product-list-container">
        <!-- 筛选栏 -->
        <div class="filter-bar">
          <div class="filter-left">
            <!-- 多级分类筛选 -->
            <div class="category-filter">
              <el-cascader
                v-model="filters.categoryPath"
                :options="categoryTree"
                :props="cascaderProps"
                placeholder="选择分类"
                clearable
                filterable
                @change="handleCategoryChange"
                style="width: 250px;"
              >
                <template #default="{ node, data }">
                  <span>{{ data.name }}</span>
                  <span v-if="data.product_count" class="category-count">({{ data.product_count }})</span>
                </template>
              </el-cascader>
            </div>
            
            <el-input
              v-model="filters.search"
              placeholder="搜索商品名称"
              clearable
              @change="handleFilterChange"
              style="width: 200px; margin-left: 10px;"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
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

        <!-- 当前筛选条件显示 -->
        <div class="filter-tags" v-if="hasActiveFilters">
          <span class="filter-label">当前筛选：</span>
          <el-tag
            v-if="currentCategoryName"
            closable
            @close="clearCategoryFilter"
            type="primary"
          >
            分类：{{ currentCategoryName }}
          </el-tag>
          <el-tag
            v-if="filters.search"
            closable
            @close="clearSearchFilter"
            type="success"
          >
            搜索：{{ filters.search }}
          </el-tag>
          <el-button
            v-if="hasActiveFilters"
            type="text"
            size="small"
            @click="clearAllFilters"
            class="clear-all-btn"
          >
            清空所有筛选
          </el-button>
        </div>
        <!-- 商品列表 -->
        <div class="product-grid" v-loading="loading">
          <div
            v-for="product in products"
            :key="product.id"
            class="product-card"
            @click="goToDetail(product.id)"
          >
            <div class="product-image">
              <img :src="product.main_image || '/default-product.jpg'" :alt="product.name" />
              <div class="product-overlay">
                <el-button type="primary" size="small" @click.stop="addToCart(product)">
                  加入购物车
                </el-button>
              </div>
            </div>
            <div class="product-info">
              <h3 class="product-name">{{ product.name }}</h3>
              <p class="product-description">{{ product.description }}</p>
              <div class="product-price">
                <span class="current-price">¥{{ product.price }}</span>
                <span v-if="product.original_price && product.original_price > product.price" 
                      class="original-price">¥{{ product.original_price }}</span>
              </div>
              <div class="product-stats">
                <span class="sales">已售 {{ product.sales || 0 }}</span>
                <span class="rating">
                  <el-rate
                    v-model="product.rating"
                    disabled
                    show-score
                    text-color="#ff9900"
                    score-template="{value}"
                  />
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-if="!loading && products.length === 0" class="empty-state">
          <el-empty description="暂无商品" />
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
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import productApi from '@/api/product'
import { useCartStore } from '@/stores/cart'
import AppHeader from '@/components/Layout/AppHeader.vue'

const router = useRouter()
const route = useRoute()
const cartStore = useCartStore()

// 响应式数据
const loading = ref(false)
const products = ref([])
const categories = ref([])
const categoryTree = ref([])
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)

// 筛选条件
const filters = reactive({
  category: '',
  categoryPath: [],
  search: '',
  sort: 'default'
})

// 级联选择器配置
const cascaderProps = {
  value: 'id',
  label: 'name',
  children: 'children',
  emitPath: true,
  checkStrictly: false
}

// 计算属性
const hasActiveFilters = computed(() => {
  return filters.categoryPath.length > 0 || filters.search.trim() !== ''
})

const currentCategoryName = computed(() => {
  if (filters.categoryPath.length === 0) return ''
  
  // 根据categoryPath找到对应的分类名称
  const findCategoryName = (categories, targetId) => {
    for (const category of categories) {
      if (category.id === targetId) {
        return category.name
      }
      if (category.children && category.children.length > 0) {
        const found = findCategoryName(category.children, targetId)
        if (found) return found
      }
    }
    return ''
  }
  
  const lastCategoryId = filters.categoryPath[filters.categoryPath.length - 1]
  return findCategoryName(categoryTree.value, lastCategoryId)
})

// 获取商品分类
const getCategories = async () => {
  try {
    const response = await productApi.getCategories()
    categories.value = response.results || response
    
    // 构建分类树结构
    categoryTree.value = buildCategoryTree(categories.value)
  } catch (error) {
    console.error('获取分类失败:', error)
  }
}

// 构建分类树结构
const buildCategoryTree = (categories) => {
  const categoryMap = new Map()
  const rootCategories = []

  // 创建分类映射
  categories.forEach(category => {
    categoryMap.set(category.id, { ...category, children: [] })
  })

  // 构建树结构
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

// 构建分类路径（从子分类到根分类的完整路径）
const buildCategoryPath = (targetCategoryId) => {
  const path = []
  
  // 在所有分类中查找目标分类及其父级路径
  const findCategoryPath = (categories, targetId, currentPath = []) => {
    for (const category of categories) {
      const newPath = [...currentPath, category.id]
      
      if (category.id === targetId) {
        return newPath
      }
      
      if (category.children && category.children.length > 0) {
        const found = findCategoryPath(category.children, targetId, newPath)
        if (found) return found
      }
    }
    return null
  }
  
  const foundPath = findCategoryPath(categoryTree.value, targetCategoryId)
  return foundPath || [targetCategoryId]
}

// 获取商品列表
const getProducts = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      search: filters.search,
      sort: filters.sort
    }
    
    // 处理分类筛选
    if (filters.categoryPath.length > 0) {
      params.category = filters.categoryPath[filters.categoryPath.length - 1]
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
    console.error('获取商品列表失败:', error)
    ElMessage.error('获取商品列表失败')
  } finally {
    loading.value = false
  }
}

// 分类选择变化处理
const handleCategoryChange = (value) => {
  // value现在是路径数组，直接赋值
  filters.categoryPath = value || []
  currentPage.value = 1
  getProducts()
}

// 清空筛选条件
const clearFilters = () => {
  filters.categoryPath = []
  filters.search = ''
  filters.sort = 'default'
  handleFilterChange()
}

// 清空单个筛选条件
const clearCategoryFilter = () => {
  filters.categoryPath = []
  handleFilterChange()
}

const clearSearchFilter = () => {
  filters.search = ''
  handleFilterChange()
}

// 筛选条件变化处理
const handleFilterChange = () => {
  currentPage.value = 1
  getProducts()
}

// 分页大小变化处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  getProducts()
}

// 当前页变化处理
const handleCurrentChange = (page) => {
  currentPage.value = page
  getProducts()
}

// 跳转到商品详情
const goToDetail = (productId) => {
  router.push(`/product/${productId}`)
}

// 添加到购物车
const addToCart = async (product) => {
  try {
    await cartStore.addToCart(product.id, 1)
    ElMessage.success(`${product.name} 已加入购物车`)
  } catch (error) {
    console.error('添加到购物车失败:', error)
    ElMessage.error('添加到购物车失败')
  }
}

// 监听路由参数变化
watch(() => route.query, (newQuery) => {
  if (newQuery.category) {
    // 构建完整的分类路径
    const categoryId = parseInt(newQuery.category)
    const categoryPath = buildCategoryPath(categoryId)
    filters.categoryPath = categoryPath
  }
  handleFilterChange()
}, { immediate: true })

// 监听筛选条件变化（除了分类，因为分类通过路由处理）
watch(() => [filters.search, filters.sort], () => {
  // 防抖处理
  clearTimeout(window.searchTimeout)
  window.searchTimeout = setTimeout(() => {
    handleFilterChange()
  }, 500)
}, { deep: true })

// 组件挂载时获取数据
onMounted(async () => {
  await getCategories()
  
  // 如果路由中有分类ID，设置初始分类
  if (route.query.category) {
    const categoryId = parseInt(route.query.category)
    const categoryPath = buildCategoryPath(categoryId)
    filters.categoryPath = categoryPath
  }
  
  await getProducts()
})
</script>

<style scoped>
.product-list-page {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.page-header {
  background: white;
  padding: 20px 0;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.page-header h1 {
  margin: 0 0 10px;
  color: #2c3e50;
  font-size: 24px;
}

.product-list-container {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.filter-left {
  display: flex;
  align-items: center;
}

.filter-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  margin-bottom: 15px;
}

.filter-tag {
  display: inline-flex;
  align-items: center;
  padding: 4px 12px;
  background: #e3f2fd;
  color: #1976d2;
  border-radius: 16px;
  font-size: 12px;
  border: 1px solid #bbdefb;
}

.filter-tag .el-icon {
  margin-left: 4px;
  cursor: pointer;
  font-size: 14px;
}

.filter-tag .el-icon:hover {
  color: #d32f2f;
}

.clear-all-btn {
  color: #666;
  font-size: 12px;
  text-decoration: underline;
  cursor: pointer;
  background: none;
  border: none;
  padding: 0;
}

.clear-all-btn:hover {
  color: #d32f2f;
}

.cascader-custom {
  width: 200px;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.product-card {
  border: 1px solid #eee;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s ease;
  cursor: pointer;
  background: white;
}

.product-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  transform: translateY(-2px);
}

.product-image {
  position: relative;
  width: 100%;
  height: 200px;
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

.product-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.product-card:hover .product-overlay {
  opacity: 1;
}

.product-info {
  padding: 15px;
}

.product-name {
  font-size: 16px;
  font-weight: 600;
  color: #2c3e50;
  margin: 0 0 8px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-description {
  font-size: 14px;
  color: #7f8c8d;
  margin: 0 0 12px;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-price {
  margin-bottom: 10px;
}

.current-price {
  font-size: 18px;
  font-weight: 600;
  color: #e74c3c;
}

.original-price {
  font-size: 14px;
  color: #95a5a6;
  text-decoration: line-through;
  margin-left: 8px;
}

.product-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #7f8c8d;
}

.empty-state {
  text-align: center;
  padding: 60px 0;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}

@media (max-width: 768px) {
  .filter-bar {
    flex-direction: column;
    gap: 15px;
  }
  
  .filter-left {
    width: 100%;
    flex-direction: column;
    gap: 10px;
  }
  
  .product-grid {
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 15px;
  }
}
</style>
