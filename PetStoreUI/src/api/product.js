import request from '@/utils/request'

const productApi = {
  // 获取商品分类
  getCategories() {
    return request({
      url: '/api/categories/',
      method: 'get'
    })
  },

  // 获取商品列表
  getProducts(params) {
    return request({
      url: '/api/products/',
      method: 'get',
      params
    })
  },

  // 获取商品详情
  getProductDetail(id) {
    return request({
      url: `/api/products/${id}/`,
      method: 'get'
    })
  },

  // 获取推荐商品
  getFeaturedProducts() {
    return request({
      url: '/api/products/featured/',
      method: 'get'
    })
  },

  // 获取轮播图
  getBanners() {
    return request({
      url: '/api/banners/',
      method: 'get'
    })
  },

  // 获取商品评价
  getReviews(params) {
    return request({
      url: '/api/reviews/',
      method: 'get',
      params
    })
  },

  // 创建商品评价
  createReview(data) {
    return request({
      url: '/api/reviews/create/',
      method: 'post',
      data
    })
  },

  // 获取商品疫苗证明
  getVaccines(productId) {
    return request({
      url: `/api/products/${productId}/vaccines/`,
      method: 'get'
    })
  },

  // 获取商品及疫苗证明信息
  getProductWithVaccines(productId) {
    return request({
      url: `/api/products/${productId}/vaccines-info/`,
      method: 'get'
    })
  }
}

export default productApi
