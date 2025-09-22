<template>
  <div class="payment-page">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <h1>订单支付</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/orders' }">我的订单</el-breadcrumb-item>
          <el-breadcrumb-item>订单支付</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="payment-container" v-loading="loading">
        <!-- 订单信息 -->
        <div class="order-info-section">
          <h2>订单信息</h2>
          <div class="order-card">
            <div class="order-header">
              <span class="order-number">订单号：{{ orderInfo.order_number }}</span>
              <span class="order-amount">¥{{ orderInfo.total_amount }}</span>
            </div>
            <div class="order-items">
              <div
                v-for="item in orderInfo.items"
                :key="item.id"
                class="order-item"
              >
                <img :src="item.product_image" :alt="item.product_name" class="item-image" />
                <div class="item-info">
                  <div class="item-name">{{ item.product_name }}</div>
                  <div class="item-price">¥{{ item.price }} × {{ item.quantity }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 支付方式选择 -->
        <div class="payment-method-section">
          <h2>选择支付方式</h2>
          <div class="payment-methods">
            <div
              v-for="method in paymentMethods"
              :key="method.id"
              class="payment-method"
              :class="{ active: selectedPaymentMethod === method.id }"
              @click="selectedPaymentMethod = method.id"
            >
              <div class="method-icon">
                <i :class="method.icon"></i>
              </div>
              <div class="method-info">
                <div class="method-name">{{ method.name }}</div>
                <div class="method-desc">{{ method.description }}</div>
              </div>
              <div class="method-radio">
                <el-radio v-model="selectedPaymentMethod" :label="method.id" />
              </div>
            </div>
          </div>
        </div>

        <!-- 支付金额确认 -->
        <div class="payment-summary-section">
          <h2>支付金额</h2>
          <div class="payment-summary">
            <div class="summary-row">
              <span>商品金额</span>
              <span>¥{{ orderInfo.subtotal }}</span>
            </div>
            <div class="summary-row">
              <span>运费</span>
              <span>¥{{ orderInfo.shipping_fee }}</span>
            </div>
            <div class="summary-row total">
              <span>应付金额</span>
              <span class="total-amount">¥{{ orderInfo.total_amount }}</span>
            </div>
          </div>
        </div>

        <!-- 支付按钮 -->
        <div class="payment-actions">
          <el-button size="large" @click="$router.back()">返回</el-button>
          <el-button
            type="primary"
            size="large"
            :loading="paying"
            @click="handlePayment"
            :disabled="!selectedPaymentMethod"
          >
            {{ paying ? '支付中...' : `立即支付 ¥${orderInfo.total_amount}` }}
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import orderApi from '@/api/order'

const router = useRouter()
const route = useRoute()

// 响应式数据
const loading = ref(false)
const paying = ref(false)
const selectedPaymentMethod = ref('')
const orderInfo = ref({
  id: '',
  order_number: '',
  total_amount: '0.00',
  subtotal: '0.00',
  shipping_fee: '0.00',
  items: []
})

// 支付方式
const paymentMethods = ref([
  {
    id: 'wechat',
    name: '微信支付',
    description: '使用微信扫码支付',
    icon: 'el-icon-chat-dot-round'
  },
  {
    id: 'alipay',
    name: '支付宝',
    description: '推荐使用支付宝安全快捷支付',
    icon: 'el-icon-wallet'
  },
  {
    id: 'mock',
    name: '模拟支付',
    description: '仅用于测试，直接模拟支付成功',
    icon: 'el-icon-money'
  }
])

// 获取订单信息
const getOrderInfo = async () => {
  loading.value = true
  try {
    const orderId = route.params.id
    const response = await orderApi.getOrderDetail(orderId)
    
    orderInfo.value = {
      id: response.id,
      order_number: response.order_no,
      total_amount: response.total_amount,
      subtotal: (parseFloat(response.total_amount) - parseFloat(response.shipping_fee || 0)).toFixed(2),
      shipping_fee: response.shipping_fee || '0.00',
      items: response.items || []
    }
  } catch (error) {
    console.error('获取订单信息失败:', error)
    ElMessage.error('获取订单信息失败')
    // 如果获取失败，返回上一页
    router.back()
  } finally {
    loading.value = false
  }
}

// 处理支付
const handlePayment = async () => {
  if (!selectedPaymentMethod.value) {
    ElMessage.warning('请选择支付方式')
    return
  }

  paying.value = true
  try {
    let response
    
    if (selectedPaymentMethod.value === 'mock') {
      // 模拟支付
      response = await orderApi.simulatePayment(orderInfo.value.id, selectedPaymentMethod.value)
      ElMessage.success('模拟支付成功')
    } else {
      // 真实支付（微信、支付宝）
      response = await orderApi.payOrder(orderInfo.value.id, {
        payment_method: selectedPaymentMethod.value,
        amount: orderInfo.value.total_amount
      })
      
      // 对于真实支付，这里应该跳转到第三方支付页面
      // 现在暂时模拟支付成功
      ElMessage.success('支付成功')
    }
    
    // 跳转到支付结果页面
    router.push({
      path: '/payment/result',
      query: {
        status: 'success',
        order_id: orderInfo.value.id,
        order_no: orderInfo.value.order_number,
        amount: orderInfo.value.total_amount,
        payment_method: selectedPaymentMethod.value
      }
    })
  } catch (error) {
    console.error('支付失败:', error)
    ElMessage.error('支付失败，请重试')
    
    // 跳转到支付失败页面
    router.push({
      path: '/payment/result',
      query: {
        status: 'failed',
        order_id: orderInfo.value.id,
        order_no: orderInfo.value.order_number,
        payment_method: selectedPaymentMethod.value
      }
    })
  } finally {
    paying.value = false
  }
}

// 组件挂载时获取订单信息
onMounted(() => {
  getOrderInfo()
})
</script>

<style scoped>
.payment-page {
  min-height: 100vh;
  background: #f8f9fa;
  padding: 20px 0;
}

.container {
  max-width: 800px;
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

.payment-container > div {
  margin-bottom: 30px;
}

.payment-container h2 {
  font-size: 1.3rem;
  color: #2c3e50;
  margin-bottom: 20px;
  padding-left: 10px;
  border-left: 4px solid #409eff;
}

/* 订单信息 */
.order-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #f0f0f0;
}

.order-number {
  color: #7f8c8d;
  font-size: 0.9rem;
}

.order-amount {
  font-size: 1.5rem;
  font-weight: bold;
  color: #e74c3c;
}

.order-items {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.order-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.item-image {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  object-fit: cover;
}

.item-info {
  flex: 1;
}

.item-name {
  font-size: 1rem;
  color: #2c3e50;
  margin-bottom: 5px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-price {
  color: #7f8c8d;
  font-size: 0.9rem;
}

/* 支付方式 */
.payment-methods {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.payment-method {
  display: flex;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: all 0.3s ease;
}

.payment-method:hover {
  background-color: #f8f9fa;
}

.payment-method.active {
  background-color: #ecf5ff;
  border-color: #409eff;
}

.payment-method:last-child {
  border-bottom: none;
}

.method-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: #409eff;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
  color: white;
  font-size: 1.2rem;
}

.method-info {
  flex: 1;
}

.method-name {
  font-size: 1.1rem;
  color: #2c3e50;
  font-weight: 600;
  margin-bottom: 5px;
}

.method-desc {
  color: #7f8c8d;
  font-size: 0.9rem;
}

/* 支付金额 */
.payment-summary {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.summary-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  font-size: 1rem;
}

.summary-row:last-child {
  margin-bottom: 0;
}

.summary-row.total {
  padding-top: 15px;
  border-top: 1px solid #f0f0f0;
  font-size: 1.2rem;
  font-weight: bold;
}

.total-amount {
  color: #e74c3c;
  font-size: 1.5rem;
}

/* 支付按钮 */
.payment-actions {
  display: flex;
  justify-content: center;
  gap: 20px;
  padding: 30px 0;
}

.payment-actions .el-button {
  padding: 15px 40px;
  font-size: 1.1rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .container {
    padding: 0 15px;
  }
  
  .order-header {
    flex-direction: column;
    gap: 10px;
    text-align: center;
  }
  
  .payment-method {
    padding: 15px 20px;
  }
  
  .method-icon {
    width: 35px;
    height: 35px;
    font-size: 1rem;
  }
  
  .payment-actions {
    flex-direction: column;
  }
  
  .payment-actions .el-button {
    width: 100%;
  }
}
</style>
