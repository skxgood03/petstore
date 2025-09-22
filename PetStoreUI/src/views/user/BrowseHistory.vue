<template>
  <div class="browse-history-page">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <h1>浏览历史</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>浏览历史</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <!-- 操作栏 -->
      <div class="action-bar">
        <div class="history-count">
          共 {{ total }} 条浏览记录
        </div>
        <el-button
          type="danger"
          size="small"
          :disabled="historyList.length === 0"
          @click="clearAllHistory"
        >
          清空历史
        </el-button>
      </div>

      <!-- 历史记录列表 -->
      <div class="history-container" v-loading="loading">
        <div v-if="historyList.length > 0" class="history-list">
          <div
            v-for="item in historyList"
            :key="item.id"
            class="history-item"
          >
            <div class="product-image" @click="goToProduct(item.product.id)">
              <img :src="item.product.main_image" :alt="item.product.name" />
            </div>
            
            <div class="product-info" @click="goToProduct(item.product.id)">
              <h3 class="product-name">{{ item.product.name }}</h3>
              <div class="product-category">{{ item.product.category_name }}</div>
              <div class="product-price">
                <span class="current-price">¥{{ item.product.price }}</span>
                <span class="original-price" v-if="item.product.original_price && item.product.price < item.product.original_price">
                  ¥{{ item.product.original_price }}
                </span>
              </div>
              <div class="browse-time">
                浏览时间：{{ formatTime(item.created_at) }}
              </div>
            </div>
            
            <div class="item-actions">
              <el-button
                type="primary"
                size="small"
                @click="addToCart(item.product)"
              >
                加入购物车
              </el-button>
              <el-button
                type="text"
                size="small"
                @click="removeHistory(item.id)"
              >
                删除
              </el-button>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-if="!loading && historyList.length === 0" class="empty-state">
          <el-empty description="暂无浏览记录">
            <el-button type="primary" @click="$router.push('/')">去逛逛</el-button>
          </el-empty>
        </div>

        <!-- 分页 -->
        <div class="pagination-container" v-if="total > 0">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50]"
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
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import cartApi from '@/api/cart'

const router = useRouter()

// 响应式数据
const loading = ref(false)
const historyList = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 模拟API - 获取浏览历史
const getBrowseHistory = async () => {
  loading.value = true
  try {
    // 这里应该调用真实的API
    // const response = await browseHistoryApi.getHistory({ page: currentPage.value, page_size: pageSize.value })
    
    // 模拟数据
    const mockData = {
      results: [
        {
          id: 1,
          product: {
            id: 301,
            name: '洁西 幼兔专属轻奢口粮 宠物兔饲料兔兔通用营养粮食2.5kg',
            category_name: '宠物粮食',
            price: '3447.00',
            original_price: '3791.70',
            main_image: 'https://images.unsplash.com/photo-1601758228041-f3b2795255f1?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80'
          },
          created_at: '2024-01-15T10:30:00Z'
        },
        {
          id: 2,
          product: {
            id: 302,
            name: '愛肯拿（ACANA）狗粮 鸭肉梨幼犬成犬去泪痕全价通用原装粮11.4kg',
            category_name: '宠物粮食',
            price: '899.00',
            original_price: '999.00',
            main_image: 'https://images.unsplash.com/photo-1552053831-71594a27632d?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80'
          },
          created_at: '2024-01-14T15:20:00Z'
        }
      ],
      count: 2
    }
    
    historyList.value = mockData.results
    total.value = mockData.count
  } catch (error) {
    console.error('获取浏览历史失败:', error)
    ElMessage.error('获取浏览历史失败')
  } finally {
    loading.value = false
  }
}

// 删除单条历史记录
const removeHistory = async (historyId) => {
  try {
    await ElMessageBox.confirm('确定要删除这条浏览记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    // 这里应该调用真实的API
    // await browseHistoryApi.deleteHistory(historyId)
    
    // 模拟删除
    historyList.value = historyList.value.filter(item => item.id !== historyId)
    total.value = total.value - 1
    
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除历史记录失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 清空所有历史记录
const clearAllHistory = async () => {
  try {
    await ElMessageBox.confirm('确定要清空所有浏览记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    // 这里应该调用真实的API
    // await browseHistoryApi.clearHistory()
    
    // 模拟清空
    historyList.value = []
    total.value = 0
    
    ElMessage.success('清空成功')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('清空历史记录失败:', error)
      ElMessage.error('清空失败')
    }
  }
}

// 添加到购物车
const addToCart = async (product) => {
  try {
    const cartData = {
      product: product.id,
      quantity: 1
    }
    
    await cartApi.addToCart(cartData)
    ElMessage.success(`${product.name} 已加入购物车`)
  } catch (error) {
    console.error('添加到购物车失败:', error)
    ElMessage.error('添加到购物车失败')
  }
}

// 跳转到商品详情
const goToProduct = (productId) => {
  router.push(`/product/${productId}`)
}

// 格式化时间
const formatTime = (timeString) => {
  const date = new Date(timeString)
  const now = new Date()
  const diff = now - date
  
  const minutes = Math.floor(diff / (1000 * 60))
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  
  if (minutes < 60) {
    return `${minutes}分钟前`
  } else if (hours < 24) {
    return `${hours}小时前`
  } else if (days < 7) {
    return `${days}天前`
  } else {
    return date.toLocaleDateString('zh-CN')
  }
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  getBrowseHistory()
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  getBrowseHistory()
}

// 组件挂载时获取数据
onMounted(() => {
  getBrowseHistory()
})
</script>

<style scoped>
.browse-history-page {
  min-height: 100vh;
  background: #f8f9fa;
  padding: 20px 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.page-header {
  margin-bottom: 30px;
}

.page-header h1 {
  font-size: 2rem;
  color: #2c3e50;
  margin-bottom: 10px;
}

.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.history-count {
  color: #7f8c8d;
  font-size: 0.9rem;
}

.history-list {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.history-item {
  display: flex;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  transition: background-color 0.3s ease;
}

.history-item:hover {
  background-color: #f8f9fa;
}

.history-item:last-child {
  border-bottom: none;
}

.product-image {
  width: 100px;
  height: 100px;
  border-radius: 12px;
  overflow: hidden;
  margin-right: 20px;
  cursor: pointer;
  flex-shrink: 0;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.product-image:hover img {
  transform: scale(1.05);
}

.product-info {
  flex: 1;
  cursor: pointer;
}

.product-name {
  font-size: 1.1rem;
  color: #2c3e50;
  margin-bottom: 8px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.4;
}

.product-category {
  font-size: 0.9rem;
  color: #7f8c8d;
  margin-bottom: 8px;
}

.product-price {
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.current-price {
  font-size: 1.2rem;
  font-weight: bold;
  color: #e74c3c;
}

.original-price {
  font-size: 0.9rem;
  color: #bdc3c7;
  text-decoration: line-through;
}

.browse-time {
  font-size: 0.8rem;
  color: #95a5a6;
}

.item-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex-shrink: 0;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .action-bar {
    flex-direction: column;
    gap: 15px;
    text-align: center;
  }
  
  .history-item {
    flex-direction: column;
    text-align: center;
    gap: 15px;
  }
  
  .product-image {
    margin-right: 0;
  }
  
  .item-actions {
    flex-direction: row;
    justify-content: center;
  }
}
</style>
