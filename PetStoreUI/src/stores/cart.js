import { defineStore } from 'pinia'
import { ref } from 'vue'
import cartApi from '@/api/cart'
import { ElMessage } from 'element-plus'

export const useCartStore = defineStore('cart', () => {
  const cartItems = ref([])
  const cartCount = ref(0)

  // 获取购物车列表
  const getCartList = async () => {
    try {
      const response = await cartApi.getCartList()
      const items = response.results || response.data || response || []
      cartItems.value = Array.isArray(items) ? items : []
      
      // 计算购物车商品总数量
      cartCount.value = cartItems.value.reduce((total, item) => total + (item.quantity || 0), 0)
      
      return cartItems.value
    } catch (error) {
      console.error('获取购物车失败:', error)
      cartItems.value = []
      cartCount.value = 0
      throw error
    }
  }

  // 添加商品到购物车
  const addToCart = async (productId, quantity = 1) => {
    try {
      const cartData = {
        product: productId,
        quantity: quantity
      }
      
      const response = await cartApi.addToCart(cartData)
      
      // 重新获取购物车列表以更新状态
      await getCartList()
      
      return response
    } catch (error) {
      console.error('添加到购物车失败:', error)
      throw error
    }
  }

  // 更新购物车商品数量
  const updateCartItem = async (itemId, quantity) => {
    try {
      // 找到对应的购物车项，获取商品ID
      const cartItem = cartItems.value.find(item => item.id === itemId)
      if (!cartItem) {
        throw new Error('购物车项不存在')
      }
      
      const response = await cartApi.updateCartItem(itemId, { 
        product: cartItem.product,
        quantity 
      })
      
      // 重新获取购物车列表以更新状态
      await getCartList()
      
      return response
    } catch (error) {
      console.error('更新购物车失败:', error)
      throw error
    }
  }

  // 删除购物车商品
  const deleteCartItem = async (itemId) => {
    try {
      await cartApi.deleteCartItem(itemId)
      
      // 重新获取购物车列表以更新状态
      await getCartList()
    } catch (error) {
      console.error('删除购物车商品失败:', error)
      throw error
    }
  }

  // 清空购物车
  const clearCart = async () => {
    try {
      await cartApi.clearCart()
      cartItems.value = []
      cartCount.value = 0
    } catch (error) {
      console.error('清空购物车失败:', error)
      throw error
    }
  }

  return {
    cartItems,
    cartCount,
    getCartList,
    addToCart,
    updateCartItem,
    deleteCartItem,
    clearCart
  }
})
