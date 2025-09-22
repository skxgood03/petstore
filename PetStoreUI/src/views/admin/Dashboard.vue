<template>
  <div class="dashboard">
    <div class="page-header">
      <h1>数据统计</h1>
      <p>系统运营数据概览</p>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon user-icon">
            <el-icon><User /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.totalUsers }}</div>
            <div class="stat-label">总用户数</div>
          </div>
        </div>
      </el-card>

      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon product-icon">
            <el-icon><Goods /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.totalProducts }}</div>
            <div class="stat-label">商品总数</div>
          </div>
        </div>
      </el-card>

      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon order-icon">
            <el-icon><ShoppingBag /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.totalOrders }}</div>
            <div class="stat-label">订单总数</div>
          </div>
        </div>
      </el-card>

      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon revenue-icon">
            <el-icon><Money /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">¥{{ stats.totalRevenue }}</div>
            <div class="stat-label">总营收</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 图表区域 -->
    <div class="charts-grid">
      <el-card class="chart-card">
        <template #header>
          <div class="card-header">
            <span>近7天订单趋势</span>
            <el-button type="text" @click="refreshOrderChart">刷新</el-button>
          </div>
        </template>
        <div class="chart-container" ref="orderChartRef"></div>
      </el-card>

      <el-card class="chart-card">
        <template #header>
          <div class="card-header">
            <span>商品分类占比</span>
            <el-button type="text" @click="refreshCategoryChart">刷新</el-button>
          </div>
        </template>
        <div class="chart-container" ref="categoryChartRef"></div>
      </el-card>
    </div>

    <!-- 最新动态 -->
    <div class="recent-section">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>最新订单</span>
            <el-button type="text" @click="$router.push('/admin/orders')">查看全部</el-button>
          </div>
        </template>
        
        <el-table :data="recentOrders" style="width: 100%" v-loading="ordersLoading">
          <el-table-column prop="id" label="订单号" min-width="120" />
          <el-table-column prop="user.username" label="用户" min-width="100" />
          <el-table-column prop="total_amount" label="金额" min-width="100">
            <template #default="{ row }">
              ¥{{ row.total_amount }}
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" min-width="100">
            <template #default="{ row }">
              <el-tag :type="getOrderStatusType(row.status)">
                {{ getOrderStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" min-width="150">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { User, Goods, ShoppingBag, Money } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import adminApi from '@/api/admin'
import * as echarts from 'echarts'
import { formatDate } from '@/utils/date'

// 响应式数据
const stats = reactive({
  totalUsers: 0,
  totalProducts: 0,
  totalOrders: 0,
  totalRevenue: 0
})

const recentOrders = ref([])
const ordersLoading = ref(false)

// 图表引用
const orderChartRef = ref()
const categoryChartRef = ref()
let orderChart = null
let categoryChart = null

// 获取统计数据
const getStats = async () => {
  try {
    const response = await adminApi.getStats()
    if (response && response.data) {
      const data = response.data
      stats.totalUsers = data.users?.total || 0
      stats.totalProducts = data.products?.total || 0
      stats.totalOrders = data.orders?.total || 0
      stats.totalRevenue = data.sales?.total || 0
      
      // 更新图表数据
      if (data.daily_orders && data.daily_orders.length > 0) {
        updateOrderChart(data.daily_orders)
      }
      
      if (data.category_stats && data.category_stats.length > 0) {
        updateCategoryChart(data.category_stats)
      }
    }
  } catch (error) {
    console.error('获取统计数据失败:', error)
    ElMessage.error('获取统计数据失败')
  }
}

// 获取最新订单
const getRecentOrders = async () => {
  ordersLoading.value = true
  try {
    const response = await adminApi.getRecentOrders()
    if (response && response.data) {
      recentOrders.value = response.data
    }
  } catch (error) {
    console.error('获取最新订单失败:', error)
    ElMessage.error('获取最新订单失败')
  } finally {
    ordersLoading.value = false
  }
}

// 初始化订单趋势图表
const initOrderChart = () => {
  if (orderChart) {
    orderChart.dispose()
  }
  
  orderChart = echarts.init(orderChartRef.value)
  
  const option = {
    title: {
      show: false
    },
    tooltip: {
      trigger: 'axis'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: []
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '订单数',
        type: 'line',
        stack: 'Total',
        smooth: true,
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [{
              offset: 0, color: 'rgba(64, 158, 255, 0.3)'
            }, {
              offset: 1, color: 'rgba(64, 158, 255, 0.1)'
            }]
          }
        },
        itemStyle: {
          color: '#409EFF'
        },
        data: []
      }
    ]
  }
  
  orderChart.setOption(option)
}

// 更新订单趋势图表
const updateOrderChart = (dailyOrders) => {
  if (!orderChart || !dailyOrders || dailyOrders.length === 0) return
  
  const dates = dailyOrders.map(item => item.date)
  const counts = dailyOrders.map(item => item.count)
  
  const option = {
    xAxis: {
      data: dates
    },
    series: [{
      data: counts
    }]
  }
  
  orderChart.setOption(option, false)
}

// 初始化分类占比图表
const initCategoryChart = () => {
  if (categoryChart) {
    categoryChart.dispose()
  }
  
  categoryChart = echarts.init(categoryChartRef.value)
  
  const option = {
    title: {
      show: false
    },
    tooltip: {
      trigger: 'item'
    },
    legend: {
      orient: 'vertical',
      left: 'left'
    },
    series: [
      {
        name: '商品分类',
        type: 'pie',
        radius: '50%',
        data: [],
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }
    ]
  }
  
  categoryChart.setOption(option)
}

// 更新分类图表
const updateCategoryChart = (categoryStats) => {
  if (!categoryChart || !categoryStats || categoryStats.length === 0) return
  
  const option = {
    series: [{
      data: categoryStats
    }]
  }
  
  categoryChart.setOption(option, false)
}

// 刷新图表
const refreshOrderChart = () => {
  getStats()
}

const refreshCategoryChart = () => {
  getStats()
}

// 工具函数
const getOrderStatusType = (status) => {
  const statusMap = {
    pending: 'warning',
    paid: 'success',
    shipped: 'info',
    delivered: 'success',
    cancelled: 'danger'
  }
  return statusMap[status] || 'info'
}

const getOrderStatusText = (status) => {
  const statusMap = {
    pending: '待支付',
    paid: '已支付',
    shipped: '已发货',
    delivered: '已送达',
    cancelled: '已取消'
  }
  return statusMap[status] || '未知'
}


// 组件挂载
onMounted(async () => {
  await getRecentOrders()
  
  nextTick(async () => {
    // 先初始化图表
    initOrderChart()
    initCategoryChart()
    
    // 然后获取数据并更新图表
    await getStats()
    
    // 监听窗口大小变化
    window.addEventListener('resize', () => {
      orderChart?.resize()
      categoryChart?.resize()
    })
  })
})
</script>

<style scoped>
.dashboard {
  padding: 0;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.page-header p {
  color: #909399;
  margin: 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 24px;
  margin-bottom: 24px;
}

.stat-card {
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: #fff;
}

.user-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.product-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.order-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.revenue-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  line-height: 1;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 24px;
  margin-bottom: 24px;
}

.chart-card {
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chart-container {
  height: 300px;
  width: 100%;
}

.recent-section {
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header span {
  font-weight: 600;
  color: #303133;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .stat-number {
    font-size: 24px;
  }
  
  .chart-container {
    height: 250px;
  }
}
</style>

