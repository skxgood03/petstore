<template>
  <div class="order-detail-page">
    <div class="container">
      <div class="page-header">
        <h1>订单详情</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/orders' }">我的订单</el-breadcrumb-item>
          <el-breadcrumb-item>订单详情</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="order-detail-container" v-loading="loading">
        <div v-if="order.id" class="order-detail">
          <!-- 订单状态 -->
          <div class="order-status-section">
            <div class="status-info">
              <el-tag :type="getStatusType(order.status)" size="large">
                {{ getStatusText(order.status) }}
              </el-tag>
              <p class="status-desc">{{ getStatusDesc(order.status) }}</p>
            </div>
          </div>

          <!-- 订单信息 -->
          <div class="order-info-section">
            <h2>订单信息</h2>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="订单号">{{ order.order_no }}</el-descriptions-item>
              <el-descriptions-item label="下单时间">{{ formatDate(order.created_at) }}</el-descriptions-item>
              <el-descriptions-item label="订单状态">
                <el-tag :type="getStatusType(order.status)">{{ order.status_display }}</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="支付方式">在线支付</el-descriptions-item>
              <el-descriptions-item label="配送方式">快递配送</el-descriptions-item>
              <el-descriptions-item label="运费">¥{{ order.shipping_fee || 0 }}</el-descriptions-item>
            </el-descriptions>
          </div>

          <!-- 物流信息 -->
          <div v-if="order.status === 'shipped' || order.status === 'delivered'" class="shipping-section">
            <h2>物流信息</h2>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="物流公司">{{ order.shipping_company || '暂无' }}</el-descriptions-item>
              <el-descriptions-item label="物流单号">{{ order.tracking_number || '暂无' }}</el-descriptions-item>
              <el-descriptions-item label="发货时间">{{ formatDate(order.shipped_at) }}</el-descriptions-item>
              <el-descriptions-item label="物流状态">
                <el-tag :type="order.status === 'delivered' ? 'success' : 'info'">
                  {{ order.status === 'delivered' ? '已送达' : '运输中' }}
                </el-tag>
              </el-descriptions-item>
            </el-descriptions>
          </div>

          <!-- 退款信息 -->
          <div v-if="order.status === 'refunded'" class="refund-section">
            <h2>退款信息</h2>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="退款金额">¥{{ order.refund_amount }}</el-descriptions-item>
              <el-descriptions-item label="退款时间">{{ formatDate(order.refunded_at) }}</el-descriptions-item>
              <el-descriptions-item label="退款原因" :span="2">{{ order.refund_reason || '暂无' }}</el-descriptions-item>
            </el-descriptions>
          </div>

          <!-- 收货地址 -->
          <div class="address-section">
            <h2>收货地址</h2>
            <div class="address-info">
              <div class="address-header">
                <span class="contact">{{ order.receiver_name }} {{ order.receiver_phone }}</span>
              </div>
              <div class="address-detail">
                {{ order.receiver_address }}
              </div>
            </div>
          </div>

          <!-- 商品信息 -->
          <div class="products-section">
            <h2>商品信息</h2>
            <div class="products-list">
              <div v-for="item in order.items" :key="item.id" class="product-item">
                <img :src="item.product_image || item.product_info?.main_image || '/default-product.jpg'" :alt="item.product_name" />
                <div class="product-info">
                  <h3>{{ item.product_name }}</h3>
                </div>
                <div class="product-price">
                  <span>¥{{ item.price }}</span>
                </div>
                <div class="product-quantity">
                  x{{ item.quantity }}
                </div>
                <div class="product-total">
                  ¥{{ item.subtotal }}
                </div>
              </div>
            </div>
          </div>

          <!-- 费用明细 -->
          <div class="cost-section">
            <h2>费用明细</h2>
            <div class="cost-details">
              <div class="cost-item">
                <span class="label">商品总价:</span>
                <span class="value">¥{{ calculateSubtotal() }}</span>
              </div>
              <div class="cost-item">
                <span class="label">运费:</span>
                <span class="value">¥{{ order.shipping_fee || 0 }}</span>
              </div>
              <div class="cost-item">
                <span class="label">优惠金额:</span>
                <span class="value discount">-¥0</span>
              </div>
              <div class="cost-item total">
                <span class="label">实付金额:</span>
                <span class="value">¥{{ order.total_amount }}</span>
              </div>
            </div>
          </div>

          <!-- 操作按钮 -->
          <div class="actions-section">
            <el-button
              v-if="order.status === 'pending'"
              type="primary"
              @click="payOrder"
            >
              立即付款
            </el-button>
            <el-button
              v-if="order.status === 'shipped'"
              type="primary"
              @click="confirmReceive"
            >
              确认收货
            </el-button>
            <el-button
              v-if="order.status === 'delivered'"
              type="primary"
              @click="reviewOrder"
            >
              评价商品
            </el-button>
            <el-button
              v-if="order.status === 'pending'"
              type="danger"
              @click="cancelOrder"
            >
              取消订单
            </el-button>
            <el-button
              v-if="['paid', 'shipped'].includes(order.status)"
              type="warning"
              @click="requestRefund"
            >
              申请退款
            </el-button>
            <el-button @click="goBack">返回订单列表</el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import orderApi from '@/api/order'

const route = useRoute()
const router = useRouter()

// 响应式数据
const loading = ref(false)
const order = ref({})

// 计算属性
const orderId = computed(() => route.params.id)

// 获取订单详情
const getOrderDetail = async () => {
  loading.value = true
  try {
    const response = await orderApi.getOrderDetail(orderId.value)
    order.value = response
  } catch (error) {
    console.error('获取订单详情失败:', error)
    if (error.response && error.response.status === 404) {
      ElMessage.error('订单不存在')
      // 3秒后跳转到订单列表
      setTimeout(() => {
        router.push('/orders')
      }, 3000)
    } else {
      ElMessage.error('获取订单详情失败')
    }
  } finally {
    loading.value = false
  }
}

// 计算商品总价
const calculateSubtotal = () => {
  if (!order.value.items || order.value.items.length === 0) {
    return '0.00'
  }
  const total = order.value.items.reduce((sum, item) => {
    return sum + parseFloat(item.subtotal || 0)
  }, 0)
  return total.toFixed(2)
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
    cancelled: '已取消',
    refunded: '已退款'
  }
  return statusMap[status] || '未知状态'
}

// 获取状态描述
const getStatusDesc = (status) => {
  const statusMap = {
    pending: '请在24小时内完成支付，超时订单将自动取消',
    paid: '商家正在准备您的商品，请耐心等待',
    shipped: '商品已发货，请注意查收',
    delivered: '订单已送达，感谢您的购买',
    cancelled: '订单已取消',
    refunded: '订单已退款，退款金额将在3-7个工作日内到账'
  }
  return statusMap[status] || ''
}

// 格式化日期
const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 格式化规格
const formatSpecs = (specs) => {
  if (!specs) return ''
  return Object.entries(specs).map(([key, value]) => `${key}: ${value}`).join(', ')
}

// 支付订单
const payOrder = async () => {
  try {
    // 检查订单状态
    if (order.value.status !== 'pending') {
      ElMessage.error('订单状态不允许支付')
      return
    }
    
    // 添加默认支付方式
    const paymentData = {
      payment_method: 'mock'  // 使用模拟支付
    }
    await orderApi.payOrder(order.value.id, paymentData)
    ElMessage.success('支付成功')
    // 重新获取订单详情
    getOrderDetail()
  } catch (error) {
    console.error('支付失败:', error)
    if (error.response?.data?.error) {
      ElMessage.error(error.response.data.error)
    } else {
      ElMessage.error('支付失败')
    }
  }
}

// 确认收货
const confirmReceive = async () => {
  try {
    await ElMessageBox.confirm('确认收货后，订单将完成，确定要收货吗？', '确认收货', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await orderApi.confirmOrder(order.value.id)
    ElMessage.success('收货成功')
    getOrderDetail()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('确认收货失败:', error)
      ElMessage.error('确认收货失败')
    }
  }
}

// 评价订单
const reviewOrder = () => {
  router.push(`/review/${order.value.id}`)
}

// 取消订单
const cancelOrder = async () => {
  try {
    await ElMessageBox.confirm('确定要取消这个订单吗？', '取消订单', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await orderApi.cancelOrder(order.value.id)
    ElMessage.success('订单已取消')
    getOrderDetail()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
      if (error.response && error.response.status === 404) {
        ElMessage.error('订单不存在')
      } else if (error.response && error.response.status === 400) {
        ElMessage.error('订单状态不允许取消')
      } else {
        ElMessage.error('取消订单失败')
      }
    }
  }
}

// 申请退款
const requestRefund = async () => {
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
      amount: order.value.total_amount
    }
    
    await orderApi.requestRefund(order.value.id, refundData)
    ElMessage.success('退款申请已提交，请等待处理')
    
    // 重新获取订单详情以更新状态
    getOrderDetail()
    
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

// 返回订单列表
const goBack = () => {
  router.push('/orders')
}

// 组件挂载时获取数据
onMounted(() => {
  getOrderDetail()
})
</script>

<style scoped>
.order-detail-page {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding: 20px 0;
}

.container {
  max-width: 1000px;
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

.order-detail-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.order-detail {
  padding: 30px;
}

.order-status-section {
  text-align: center;
  padding: 30px 0;
  margin-bottom: 30px;
  border-bottom: 1px solid #eee;
}

.status-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.status-desc {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.order-info-section,
.address-section,
.products-section,
.cost-section {
  margin-bottom: 30px;
  padding-bottom: 30px;
  border-bottom: 1px solid #eee;
}

.order-info-section:last-child,
.address-section:last-child,
.products-section:last-child,
.cost-section:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.order-info-section h2,
.address-section h2,
.products-section h2,
.cost-section h2 {
  margin: 0 0 20px;
  font-size: 18px;
  color: #2c3e50;
}

.address-info {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.address-header {
  margin-bottom: 10px;
}

.contact {
  font-weight: 500;
  color: #2c3e50;
}

.address-detail {
  color: #7f8c8d;
  line-height: 1.5;
}

.products-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.product-item {
  display: grid;
  grid-template-columns: 80px 1fr 100px 80px 100px;
  gap: 15px;
  align-items: center;
  padding: 15px;
  border: 1px solid #eee;
  border-radius: 8px;
}

.product-item img {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 4px;
}

.product-info h3 {
  margin: 0 0 5px;
  font-size: 16px;
  color: #2c3e50;
}

.product-info p {
  margin: 0;
  font-size: 12px;
  color: #7f8c8d;
}

.product-price,
.product-quantity,
.product-total {
  text-align: center;
  font-size: 16px;
  color: #2c3e50;
}

.product-price {
  font-weight: 600;
  color: #e74c3c;
}

.product-total {
  font-weight: 600;
  color: #e74c3c;
}

.cost-details {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-width: 300px;
  margin-left: auto;
}

.cost-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
}

.cost-item.total {
  font-size: 18px;
  font-weight: 600;
  color: #e74c3c;
  border-top: 1px solid #eee;
  padding-top: 10px;
}

.cost-item .discount {
  color: #27ae60;
}

.actions-section {
  display: flex;
  justify-content: center;
  gap: 15px;
  padding-top: 30px;
  border-top: 1px solid #eee;
}

@media (max-width: 768px) {
  .product-item {
    grid-template-columns: 1fr;
    text-align: center;
    gap: 10px;
  }
  
  .cost-details {
    max-width: 100%;
  }
  
  .actions-section {
    flex-direction: column;
    align-items: center;
  }
}
</style>
