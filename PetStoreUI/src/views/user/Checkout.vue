<template>
  <div class="checkout-page">
    <div class="container">
      <div class="page-header">
        <h1>结算订单</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/cart' }">购物车</el-breadcrumb-item>
          <el-breadcrumb-item>结算订单</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="checkout-container" v-loading="loading">
        <div class="checkout-content">
          <!-- 收货地址 -->
          <div class="section address-section">
            <h2>收货地址</h2>
            <div class="address-list">
              <div v-if="addresses.length === 0" class="no-address">
                <p>暂无收货地址</p>
                <el-button type="primary" @click="addAddress">添加地址</el-button>
              </div>
              <div v-else class="address-options">
                <el-radio-group v-model="selectedAddress">
                  <div v-for="address in addresses" :key="address.id" class="address-item">
                    <el-radio :label="address.id">
                      <div class="address-content">
                        <div class="address-info">
                          <span class="name">{{ address.receiver_name }}</span>
                          <span class="phone">{{ address.receiver_phone }}</span>
                          <el-tag v-if="address.is_default" type="primary" size="small">默认</el-tag>
                        </div>
                        <div class="address-detail">
                          {{ address.province }} {{ address.city }} {{ address.district }} {{ address.detail_address }}
                        </div>
                      </div>
                    </el-radio>
                  </div>
                </el-radio-group>
                <el-button type="text" @click="addAddress">添加新地址</el-button>
              </div>
            </div>
          </div>

          <!-- 商品信息 -->
          <div class="section goods-section">
            <h2>商品信息</h2>
            <div class="goods-list">
              <div v-for="item in orderItems" :key="item.id" class="goods-item">
                <img :src="item.product_image || '/default-product.jpg'" :alt="item.product_name" />
                <div class="goods-info">
                  <h3>{{ item.product_name }}</h3>
                  <p class="specs" v-if="item.specifications">{{ formatSpecs(item.specifications) }}</p>
                </div>
                <div class="goods-price">
                  <span class="price">¥{{ item.product_price }}</span>
                  <span class="quantity">x{{ item.quantity }}</span>
                </div>
                <div class="goods-total">
                  ¥{{ item.subtotal }}
                </div>
              </div>
            </div>
          </div>

          <!-- 订单总计 -->
          <div class="section total-section">
            <div class="total-info">
              <div class="total-item">
                <span class="label">商品总价:</span>
                <span class="value">¥{{ subtotal.toFixed(2) }}</span>
              </div>
              <div class="total-item">
                <span class="label">运费:</span>
                <span class="value">¥{{ shippingFee.toFixed(2) }}</span>
              </div>
              <div class="total-item total">
                <span class="label">应付总额:</span>
                <span class="value">¥{{ totalAmount.toFixed(2) }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 提交订单 -->
        <div class="submit-section">
          <div class="submit-info">
            <span class="total-amount">应付总额: ¥{{ totalAmount.toFixed(2) }}</span>
          </div>
          <el-button
            type="primary"
            size="large"
            :disabled="!selectedAddress || orderItems.length === 0"
            @click="submitOrder"
            :loading="submitting"
            class="submit-btn"
          >
            提交订单
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import addressApi from '@/api/address'
import cartApi from '@/api/cart'
import orderApi from '@/api/order'

const router = useRouter()

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const addresses = ref([])
const orderItems = ref([])
const selectedAddress = ref('')
const shippingFee = ref(10) // 固定运费

// 计算属性
const subtotal = computed(() => {
  return orderItems.value.reduce((total, item) => {
    const subtotal = parseFloat(item.subtotal) || 0
    return total + subtotal
  }, 0)
})

const totalAmount = computed(() => {
  return subtotal.value + shippingFee.value
})

// 获取收货地址
const getAddresses = async () => {
  try {
    const response = await addressApi.getAddressList()
    addresses.value = response.results || response
    if (addresses.value.length > 0) {
      selectedAddress.value = addresses.value.find(addr => addr.is_default)?.id || addresses.value[0].id
    }
  } catch (error) {
    console.error('获取收货地址失败:', error)
    ElMessage.error('获取收货地址失败')
  }
}

// 获取订单商品
const getOrderItems = async () => {
  try {
    // 从路由参数或localStorage获取选中的购物车商品ID
    const selectedCartItems = JSON.parse(localStorage.getItem('selectedCartItems') || '[]')
    if (selectedCartItems.length === 0) {
      ElMessage.warning('请先选择要结算的商品')
      router.push('/cart')
      return
    }
    
    const response = await cartApi.getCartList()
    const allCartItems = response.results || response
    orderItems.value = allCartItems.filter(item => selectedCartItems.includes(item.id))
  } catch (error) {
    console.error('获取订单商品失败:', error)
    ElMessage.error('获取订单商品失败')
  }
}

// 添加地址
const addAddress = () => {
  router.push('/addresses')
}

// 提交订单
const submitOrder = async () => {
  if (!selectedAddress.value) {
    ElMessage.warning('请选择收货地址')
    return
  }

  if (orderItems.value.length === 0) {
    ElMessage.warning('请选择要购买的商品')
    return
  }

  submitting.value = true
  try {
    const orderData = {
      address_id: selectedAddress.value,
      cart_items: orderItems.value.map(item => item.id),
      remark: ''
    }
    
    const response = await orderApi.createOrder(orderData)
    ElMessage.success('订单提交成功')
    
    // 清除localStorage中的选中商品
    localStorage.removeItem('selectedCartItems')
    
    // 跳转到订单详情或支付页面
    router.push(`/order/${response.order_id}`)
  } catch (error) {
    console.error('提交订单失败:', error)
    ElMessage.error('提交订单失败')
  } finally {
    submitting.value = false
  }
}

// 格式化规格
const formatSpecs = (specs) => {
  if (!specs) return ''
  return Object.entries(specs).map(([key, value]) => `${key}: ${value}`).join(', ')
}

// 组件挂载时获取数据
onMounted(() => {
  getAddresses()
  getOrderItems()
})
</script>

<style scoped>
.checkout-page {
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

.checkout-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.checkout-content {
  padding: 30px;
}

.section {
  margin-bottom: 30px;
  padding-bottom: 30px;
  border-bottom: 1px solid #eee;
}

.section:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.section h2 {
  margin: 0 0 20px;
  font-size: 18px;
  color: #2c3e50;
}

.no-address {
  text-align: center;
  padding: 40px 0;
  color: #7f8c8d;
}

.address-item {
  padding: 15px;
  border: 1px solid #eee;
  border-radius: 8px;
  margin-bottom: 10px;
}

.address-info {
  margin-left: 10px;
}

.address-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 5px;
}

.contact {
  font-weight: 500;
  color: #2c3e50;
}

.address-detail {
  color: #7f8c8d;
  font-size: 14px;
}

.goods-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.goods-item {
  display: grid;
  grid-template-columns: 80px 1fr 120px 100px;
  gap: 15px;
  align-items: center;
  padding: 15px;
  border: 1px solid #eee;
  border-radius: 8px;
}

.goods-item img {
  width: 80px;
  height: 80px;
  object-fit: cover;
  border-radius: 4px;
}

.goods-info h3 {
  margin: 0 0 5px;
  font-size: 16px;
  color: #2c3e50;
}

.goods-info .specs {
  margin: 0;
  font-size: 12px;
  color: #7f8c8d;
}

.goods-price {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.goods-price .price {
  font-size: 16px;
  font-weight: 600;
  color: #e74c3c;
}

.goods-price .quantity {
  font-size: 14px;
  color: #7f8c8d;
}

.goods-total {
  text-align: center;
  font-size: 16px;
  font-weight: 600;
  color: #e74c3c;
}

.total-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: flex-end;
}

.total-item {
  display: flex;
  justify-content: space-between;
  width: 300px;
  font-size: 16px;
}

.total-item.total {
  font-size: 18px;
  font-weight: 600;
  color: #e74c3c;
  border-top: 1px solid #eee;
  padding-top: 10px;
}

.submit-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 30px;
  background: #f8f9fa;
  border-top: 1px solid #eee;
}

.total-amount {
  font-size: 18px;
  font-weight: 600;
  color: #e74c3c;
}

.submit-btn {
  height: 50px;
  padding: 0 40px;
  font-size: 16px;
}

@media (max-width: 768px) {
  .goods-item {
    grid-template-columns: 1fr;
    text-align: center;
  }
  
  .submit-section {
    flex-direction: column;
    gap: 15px;
  }
  
  .total-item {
    width: 100%;
  }
}
</style>
