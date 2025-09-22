<template>
  <div class="cart-page">
    <!-- 顶部导航栏 -->
    <AppHeader />
    
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <h1>购物车</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>购物车</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="cart-container" v-loading="loading">
        <!-- 购物车列表 -->
        <div v-if="cartStore.cartItems.length > 0" class="cart-content">
          <div class="cart-header">
            <el-checkbox
              v-model="selectAll"
              @change="handleSelectAll"
              :indeterminate="isIndeterminate"
            >
              全选
            </el-checkbox>
            <span class="item-count">共 {{ cartStore.cartItems.length }} 件商品</span>
            <el-button
              type="danger"
              size="small"
              :disabled="selectedItems.length === 0"
              @click="handleBatchDelete"
            >
              删除选中
            </el-button>
          </div>

          <div class="cart-list">
            <div
              v-for="item in cartStore.cartItems"
              :key="item.id"
              class="cart-item"
            >
              <div class="item-select">
                <el-checkbox
                  v-model="item.selected"
                  @change="handleItemSelect"
                />
              </div>

              <div class="item-image">
                <img
                  :src="item.product_image || '/default-product.jpg'"
                  :alt="item.product_name"
                  @click="goToProduct(item.product)"
                />
              </div>

              <div class="item-info">
                <h3 class="item-name" @click="goToProduct(item.product)">
                  {{ item.product_name }}
                </h3>
                <p class="item-specs" v-if="item.specifications">
                  {{ formatSpecs(item.specifications) }}
                </p>
              </div>

              <div class="item-price">
                <span class="current-price">¥{{ item.product_price }}</span>
              </div>

              <div class="item-quantity">
                <el-input-number
                  v-model="item.quantity"
                  :min="1"
                  :max="999"
                  @change="handleQuantityChange(item)"
                />
              </div>

              <div class="item-total">
                <span class="total-price">¥{{ item.subtotal }}</span>
              </div>

              <div class="item-actions">
                <el-button
                  type="danger"
                  size="small"
                  @click="handleDeleteItem(item.id)"
                  :icon="Delete"
                />
              </div>
            </div>
          </div>

          <!-- 购物车底部 -->
          <div class="cart-footer">
            <div class="footer-left">
              <el-checkbox
                v-model="selectAll"
                @change="handleSelectAll"
                :indeterminate="isIndeterminate"
              >
                全选
              </el-checkbox>
              <el-button type="text" @click="handleClearCart">清空购物车</el-button>
            </div>

            <div class="footer-right">
              <div class="total-info">
                <span class="selected-count">
                  已选择 {{ selectedItems.length }} 件商品
                </span>
                <div class="total-price">
                  <span class="label">合计:</span>
                  <span class="price">¥{{ totalPrice.toFixed(2) }}</span>
                </div>
              </div>
              <el-button
                type="primary"
                size="large"
                :disabled="selectedItems.length === 0"
                @click="handleCheckout"
                class="checkout-btn"
              >
                去结算
              </el-button>
            </div>
          </div>
        </div>

        <!-- 空购物车状态 -->
        <div v-else class="empty-cart">
          <el-empty description="购物车是空的">
            <el-button type="primary" @click="goToProducts">去购物</el-button>
          </el-empty>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete } from '@element-plus/icons-vue'
import { useCartStore } from '@/stores/cart'
import AppHeader from '@/components/Layout/AppHeader.vue'

const router = useRouter()
const cartStore = useCartStore()

// 响应式数据
const loading = ref(false)

// 计算属性
const selectedItems = computed(() => {
  return cartStore.cartItems.filter(item => item.selected)
})

const selectAll = computed({
  get() {
    return cartStore.cartItems.length > 0 && cartStore.cartItems.every(item => item.selected)
  },
  set(value) {
    cartStore.cartItems.forEach(item => {
      item.selected = value
    })
  }
})

const isIndeterminate = computed(() => {
  const selectedCount = cartStore.cartItems.filter(item => item.selected).length
  return selectedCount > 0 && selectedCount < cartStore.cartItems.length
})

const totalPrice = computed(() => {
  return selectedItems.value.reduce((total, item) => {
    return total + parseFloat(item.subtotal)
  }, 0)
})

// 获取购物车列表
const getCartList = async () => {
  loading.value = true
  try {
    await cartStore.getCartList()
    // 为所有商品添加选中状态
    cartStore.cartItems.forEach(item => {
      if (!('selected' in item)) {
        item.selected = false
      }
    })
  } catch (error) {
    console.error('获取购物车失败:', error)
    ElMessage.error('获取购物车失败')
  } finally {
    loading.value = false
  }
}

// 处理全选
const handleSelectAll = (value) => {
  cartStore.cartItems.forEach(item => {
    item.selected = value
  })
}

// 处理单项选择
const handleItemSelect = () => {
  // 触发计算属性更新
}

// 处理数量变化
const handleQuantityChange = async (item) => {
  try {
    await cartStore.updateCartItem(item.id, item.quantity)
    ElMessage.success('数量已更新')
  } catch (error) {
    console.error('更新数量失败:', error)
    ElMessage.error('更新数量失败')
  }
}

// 删除单个商品
const handleDeleteItem = async (itemId) => {
  try {
    await ElMessageBox.confirm('确定要删除这件商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await cartStore.deleteCartItem(itemId)
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除商品失败:', error)
      ElMessage.error('删除商品失败')
    }
  }
}

// 批量删除选中商品
const handleBatchDelete = async () => {
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedItems.value.length} 件商品吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const deletePromises = selectedItems.value.map(item => cartStore.deleteCartItem(item.id))
    await Promise.all(deletePromises)
    
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量删除失败:', error)
      ElMessage.error('批量删除失败')
    }
  }
}

// 清空购物车
const handleClearCart = async () => {
  try {
    await ElMessageBox.confirm('确定要清空购物车吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await cartStore.clearCart()
    ElMessage.success('购物车已清空')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('清空购物车失败:', error)
      ElMessage.error('清空购物车失败')
    }
  }
}

// 去结算
const handleCheckout = () => {
  if (selectedItems.value.length === 0) {
    ElMessage.warning('请选择要结算的商品')
    return
  }
  
  // 将选中的商品ID保存到localStorage
  const selectedCartItemIds = selectedItems.value.map(item => item.id)
  localStorage.setItem('selectedCartItems', JSON.stringify(selectedCartItemIds))
  
  router.push('/checkout')
}

// 跳转到商品详情
const goToProduct = (productId) => {
  router.push(`/product/${productId}`)
}

// 跳转到商品列表
const goToProducts = () => {
  router.push('/products')
}

// 格式化规格信息
const formatSpecs = (specs) => {
  if (!specs) return ''
  return Object.entries(specs).map(([key, value]) => `${key}: ${value}`).join(', ')
}

// 组件挂载时获取数据
onMounted(() => {
  getCartList()
})
</script>

<style scoped>
.cart-page {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.cart-page .container {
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

.cart-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.cart-content {
  padding: 20px;
}

.cart-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 15px 0;
  border-bottom: 1px solid #eee;
  margin-bottom: 20px;
}

.item-count {
  color: #7f8c8d;
  font-size: 14px;
}

.cart-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.cart-item {
  display: grid;
  grid-template-columns: 40px 100px 1fr 120px 150px 120px 60px;
  gap: 15px;
  align-items: center;
  padding: 20px;
  border: 1px solid #eee;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.cart-item:hover {
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.cart-item.out-of-stock {
  opacity: 0.6;
  background-color: #f8f9fa;
}

.item-select {
  display: flex;
  justify-content: center;
}

.item-image {
  width: 80px;
  height: 80px;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.item-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.item-name {
  font-size: 16px;
  font-weight: 500;
  color: #2c3e50;
  margin: 0;
  cursor: pointer;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-name:hover {
  color: #409eff;
}

.item-specs {
  font-size: 12px;
  color: #7f8c8d;
  margin: 0;
}

.item-price {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.current-price {
  font-size: 16px;
  font-weight: 600;
  color: #e74c3c;
}

.original-price {
  font-size: 12px;
  color: #95a5a6;
  text-decoration: line-through;
}

.item-quantity {
  display: flex;
  justify-content: center;
}

.item-total {
  display: flex;
  justify-content: center;
}

.total-price {
  font-size: 16px;
  font-weight: 600;
  color: #e74c3c;
}

.item-actions {
  display: flex;
  justify-content: center;
}

.cart-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 0;
  border-top: 1px solid #eee;
  margin-top: 20px;
}

.footer-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.footer-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.total-info {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 5px;
}

.selected-count {
  font-size: 14px;
  color: #7f8c8d;
}

.total-info .total-price {
  display: flex;
  align-items: baseline;
  gap: 5px;
}

.total-info .label {
  font-size: 16px;
  color: #2c3e50;
}

.total-info .price {
  font-size: 20px;
  font-weight: 600;
  color: #e74c3c;
}

.checkout-btn {
  height: 50px;
  padding: 0 30px;
  font-size: 16px;
}

.empty-cart {
  padding: 60px 20px;
  text-align: center;
}

@media (max-width: 768px) {
  .cart-item {
    grid-template-columns: 1fr;
    gap: 10px;
    text-align: center;
  }
  
  .cart-footer {
    flex-direction: column;
    gap: 15px;
  }
  
  .footer-left,
  .footer-right {
    width: 100%;
    justify-content: center;
  }
}
</style>
