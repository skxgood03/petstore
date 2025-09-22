import request from '@/utils/request'

const cartApi = {
  // 获取购物车列表
  getCartList() {
    return request({
      url: '/api/cart/',
      method: 'get'
    })
  },

  // 添加商品到购物车
  addToCart(data) {
    return request({
      url: '/api/cart/add/',
      method: 'post',
      data
    })
  },

  // 更新购物车商品数量
  updateCartItem(id, data) {
    return request({
      url: `/api/cart/${id}/`,
      method: 'put',
      data
    })
  },

  // 删除购物车商品
  deleteCartItem(id) {
    return request({
      url: `/api/cart/${id}/delete/`,
      method: 'delete'
    })
  },

  // 清空购物车
  clearCart() {
    return request({
      url: '/api/cart/clear/',
      method: 'delete'
    })
  }
}

export default cartApi
