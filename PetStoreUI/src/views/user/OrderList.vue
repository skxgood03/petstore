<template>
  <div class="order-list-page">
    <!-- 顶部导航栏 -->
    <AppHeader />
    
    <div class="container">
      <div class="page-header">
        <h1>我的订单</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>我的订单</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="order-container" v-loading="loading">
        <!-- 订单状态筛选 -->
        <div class="order-tabs">
          <el-tabs v-model="activeStatus" @tab-change="handleStatusChange">
            <el-tab-pane label="全部" name="all" />
            <el-tab-pane label="待付款" name="pending" />
            <el-tab-pane label="待发货" name="paid" />
            <el-tab-pane label="待收货" name="shipped" />
            <el-tab-pane label="已送达" name="delivered" />
            <el-tab-pane label="已取消" name="cancelled" />
            <el-tab-pane label="已退款" name="refunded" />
          </el-tabs>
        </div>

        <!-- 订单列表 -->
        <div v-if="orders.length > 0" class="order-list">
          <div v-for="order in orders" :key="order.id" class="order-item">
            <div class="order-header">
              <div class="order-info">
                <span class="order-number">订单号: {{ order.order_no }}</span>
                <span class="order-date">{{ formatDate(order.created_at) }}</span>
              </div>
              <div class="order-status">
                <el-tag :type="getStatusType(order.status)">
                  {{ order.status_display }}
                </el-tag>
              </div>
            </div>

            <div class="order-content">
              <div class="order-products">
                <div
                  v-for="item in order.items"
                  :key="item.id"
                  class="product-item"
                  @click="goToProduct(item.product || item.product_info?.id)"
                >
                  <img :src="item.product_image || item.product_info?.main_image || '/default-product.jpg'" :alt="item.product_name" />
                  <div class="product-info">
                    <h4>{{ item.product_name }}</h4>
                    <div class="product-price">
                      <span>¥{{ item.price }}</span>
                      <span class="quantity">x{{ item.quantity }}</span>
                    </div>
                  </div>
                </div>
              </div>

              <div class="order-summary">
                <div class="total-amount">
                  <span class="label">实付款:</span>
                  <span class="amount">¥{{ order.total_amount }}</span>
                </div>
              </div>
            </div>

            <div class="order-actions">
              <el-button
                v-if="order.status === 'pending'"
                type="primary"
                size="small"
                @click="payOrder(order)"
              >
                立即付款
              </el-button>
              <el-button
                v-if="order.status === 'shipped'"
                type="primary"
                size="small"
                @click="confirmReceive(order)"
              >
                确认收货
              </el-button>
              <el-button
                v-if="order.status === 'delivered'"
                type="primary"
                size="small"
                @click="reviewOrder(order)"
              >
                评价
              </el-button>
              <el-button
                v-if="order.status === 'pending'"
                type="danger"
                size="small"
                @click="cancelOrder(order)"
              >
                取消订单
              </el-button>
              <el-button
                v-if="['paid', 'shipped'].includes(order.status)"
                type="warning"
                size="small"
                @click="requestRefund(order)"
              >
                申请退款
              </el-button>
              <el-button
                size="small"
                @click="viewOrder(order.id)"
              >
                查看详情
              </el-button>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-else class="empty-state">
          <el-empty description="暂无订单">
            <el-button type="primary" @click="goToProducts">去购物</el-button>
          </el-empty>
        </div>

        <!-- 分页 -->
        <div class="pagination-container" v-if="total > 0">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :total="total"
            layout="total, prev, pager, next"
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
import orderApi from '@/api/order'
import AppHeader from '@/components/Layout/AppHeader.vue'

const router = useRouter()

// 响应式数据
const loading = ref(false)
const orders = ref([])
const activeStatus = ref('all')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 获取订单列表
const getOrders = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    
    // 如果有状态筛选
    if (activeStatus.value !== 'all') {
      params.status = activeStatus.value
    }
    
    const response = await orderApi.getOrders(params)
    orders.value = response.results || response.data || []
    total.value = response.count || response.total || 0
  } catch (error) {
    console.error('获取订单列表失败:', error)
    ElMessage.error('获取订单列表失败')
  } finally {
    loading.value = false
  }
}

// 状态变化处理
const handleStatusChange = () => {
  currentPage.value = 1
  getOrders()
}

// 分页处理
const handleCurrentChange = () => {
  getOrders()
}

// 获取状态类型
const getStatusType = (status) => {
  const statusMap = {
    pending: 'warning',
    paid: 'info',
    shipped: 'primary',
    delivered: 'success',
    cancelled: 'danger',
    refunded: 'warning'
  }
  return statusMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const statusMap = {
    pending: '待付款',
    paid: '待发货',
    shipped: '待收货',
    delivered: '已送达',
    cancelled: '已取消'
  }
  return statusMap[status] || '未知状态'
}

// 格式化日期
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

// 格式化规格
const formatSpecs = (specs) => {
  if (!specs) return ''
  return Object.entries(specs).map(([key, value]) => `${key}: ${value}`).join(', ')
}

// 支付订单
const payOrder = async (order) => {
  try {
    await orderApi.payOrder(order.id)
    ElMessage.success('支付成功')
    // 重新获取订单列表
    getOrders()
  } catch (error) {
    console.error('支付失败:', error)
    ElMessage.error('支付失败')
  }
}

// 确认收货
const confirmReceive = async (order) => {
  try {
    await ElMessageBox.confirm('确认收货后，订单将完成，确定要收货吗？', '确认收货', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await orderApi.confirmOrder(order.id)
    ElMessage.success('收货成功')
    getOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('确认收货失败:', error)
      ElMessage.error('确认收货失败')
    }
  }
}

// 评价订单
const reviewOrder = (order) => {
  router.push(`/review/${order.id}`)
}

// 取消订单
const cancelOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确定要取消这个订单吗？', '取消订单', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await orderApi.cancelOrder(order.id)
    ElMessage.success('订单已取消')
    getOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
      ElMessage.error('取消订单失败')
    }
  }
}

// 申请退款
const requestRefund = async (order) => {
  try {
    const { value: reason } = await ElMessageBox.prompt(
      '请输入退款原因：', 
      '申请退款', 
      {
        confirmButtonText: '确定申请',
        cancelButtonText: '取消',
        inputPlaceholder: '请输入退款原因（选填）',
        inputType: 'textarea',
        inputValidator: (value) => {
          // 退款原因可以为空，但如果输入了不能超过200字符
          if (value && value.length > 200) {
            return '退款原因不能超过200个字符'
          }
          return true
        }
      }
    )
    
    // 调用退款API
    const refundData = {
      reason: reason || '用户申请退款',
      amount: order.total_amount
    }
    
    await orderApi.requestRefund(order.id, refundData)
    ElMessage.success('退款申请已提交，请等待处理')
    
    // 重新获取订单列表以更新状态
    getOrders()
    
  } catch (error) {
    if (error !== 'cancel') {
      console.error('申请退款失败:', error)
      if (error.response?.data?.error) {
        ElMessage.error(error.response.data.error)
      } else {
        ElMessage.error('申请退款失败')
      }
    }
  }
}

// 查看订单详情
const viewOrder = (orderId) => {
  router.push(`/order/${orderId}`)
}

// 跳转到商品详情
const goToProduct = (productId) => {
  router.push(`/product/${productId}`)
}

// 跳转到商品列表
const goToProducts = () => {
  router.push('/products')
}

// 组件挂载时获取数据
onMounted(() => {
  getOrders()
})
</script>

<style scoped>
.order-list-page {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.order-list-page .container {
  padding-top: 20px;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h1 {
  margin: 0 0 10px;
  color: #2c3e50;
  font-size: 24px;
}

.order-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.order-tabs {
  padding: 20px 20px 0;
}

.order-list {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.order-item {
  border: 1px solid #eee;
  border-radius: 8px;
  overflow: hidden;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: #f8f9fa;
  border-bottom: 1px solid #eee;
}

.order-info {
  display: flex;
  gap: 20px;
}

.order-number {
  font-weight: 500;
  color: #2c3e50;
}

.order-date {
  color: #7f8c8d;
  font-size: 14px;
}

.order-content {
  padding: 20px;
}

.order-products {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-bottom: 15px;
}

.product-item {
  display: flex;
  gap: 15px;
  cursor: pointer;
  padding: 10px;
  border-radius: 4px;
  transition: background-color 0.3s ease;
}

.product-item:hover {
  background-color: #f8f9fa;
}

.product-item img {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 4px;
}

.product-info {
  flex: 1;
}

.product-info h4 {
  margin: 0 0 5px;
  font-size: 16px;
  color: #2c3e50;
}

.product-info p {
  margin: 0 0 10px;
  font-size: 12px;
  color: #7f8c8d;
}

.product-price {
  display: flex;
  align-items: center;
  gap: 10px;
}

.product-price span {
  font-size: 16px;
  font-weight: 600;
  color: #e74c3c;
}

.quantity {
  font-size: 14px !important;
  color: #7f8c8d !important;
  font-weight: normal !important;
}

.order-summary {
  display: flex;
  justify-content: flex-end;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

.total-amount {
  display: flex;
  align-items: center;
  gap: 10px;
}

.total-amount .label {
  color: #2c3e50;
}

.total-amount .amount {
  font-size: 18px;
  font-weight: 600;
  color: #e74c3c;
}

.order-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 15px 20px;
  background: #f8f9fa;
  border-top: 1px solid #eee;
}

.empty-state {
  padding: 60px 20px;
  text-align: center;
}

.pagination-container {
  display: flex;
  justify-content: center;
  padding: 20px;
}

@media (max-width: 768px) {
  .order-header {
    flex-direction: column;
    gap: 10px;
    align-items: flex-start;
  }
  
  .order-info {
    flex-direction: column;
    gap: 5px;
  }
  
  .order-actions {
    flex-wrap: wrap;
    justify-content: center;
  }
}
</style>
