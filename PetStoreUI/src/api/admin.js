import request from '@/utils/request'

const adminApi = {
  // 仪表板统计
  getStats() {
    return request({
      url: '/api/admin/stats/',
      method: 'get'
    })
  },

  getRecentOrders() {
    return request({
      url: '/api/admin/recent-orders/',
      method: 'get'
    })
  },

  // 用户管理
  getUserList(params) {
    return request({
      url: '/api/admin/users/',
      method: 'get',
      params
    })
  },

  createUser(data) {
    return request({
      url: '/api/admin/users/',
      method: 'post',
      data
    })
  },

  updateUser(id, data) {
    return request({
      url: `/api/admin/users/${id}`,
      method: 'put',
      data
    })
  },

  deleteUser(id) {
    return request({
      url: `/api/admin/users/${id}`,
      method: 'delete'
    })
  },

  toggleUserStatus(id, isActive) {
    return request({
      url: `/api/admin/users/${id}/toggle-status`,
      method: 'patch',
      data: { is_active: isActive }
    })
  },

  // 订单管理
  getOrderList(params) {
    return request({
      url: '/api/admin/orders/',
      method: 'get',
      params
    })
  },

  getOrderDetail(id) {
    return request({
      url: `/api/admin/orders/${id}/`,
      method: 'get'
    })
  },

  exportOrders(params) {
    return request({
      url: '/api/admin/orders/export',
      method: 'get',
      params,
      responseType: 'blob'
    })
  },

  // 商品管理
  getProductList(params) {
    console.log('getProductList - 请求参数:', params)
    const requestParams = {
      ...params,
      // 如果有search参数，将其映射为name参数
      name: params?.search || params?.name
    }
    console.log('getProductList - 最终请求参数:', requestParams)
    
    return request({
      url: '/api/admin/products/',
      method: 'get',
      params: requestParams
    })
  },

  createProduct(data) {
    return request({
      url: '/api/admin/products/',
      method: 'post',
      data
    })
  },

  updateProduct(id, data) {
    return request({
      url: `/api/admin/products/${id}`,
      method: 'put',
      data
    })
  },

  deleteProduct(id) {
    return request({
      url: `/api/admin/products/${id}`,
      method: 'delete'
    })
  },

  toggleProductStatus(id, isActive) {
    return request({
      url: `/api/admin/products/${id}/toggle-status/`,
      method: 'patch',
      data: { is_active: isActive }
    })
  },

  exportProducts(params) {
    return request({
      url: '/api/admin/products/export',
      method: 'get',
      params,
      responseType: 'blob'
    })
  },

  // 分类管理
  getCategoryList() {
    return request({
      url: '/api/admin/categories/',
      method: 'get'
    })
  },

  createCategory(data) {
    return request({
      url: '/api/admin/categories/',
      method: 'post',
      data
    })
  },

  updateCategory(id, data) {
    return request({
      url: `/api/admin/categories/${id}`,
      method: 'put',
      data
    })
  },

  deleteCategory(id) {
    return request({
      url: `/api/admin/categories/${id}`,
      method: 'delete'
    })
  },


  // 轮播图管理
  getBannerList(params) {
    return request({
      url: '/api/admin/banners/',
      method: 'get',
      params
    })
  },

  createBanner(data) {
    return request({
      url: '/api/admin/banners/',
      method: 'post',
      data
    })
  },

  updateBanner(id, data) {
    return request({
      url: `/api/admin/banners/${id}`,
      method: 'put',
      data
    })
  },

  deleteBanner(id) {
    return request({
      url: `/api/admin/banners/${id}`,
      method: 'delete'
    })
  },

  toggleBannerStatus(id, isActive) {
    return request({
      url: `/api/admin/banners/${id}/toggle-status`,
      method: 'patch',
      data: { is_active: isActive }
    })
  },

  // 订单管理操作
  shipOrder(orderId, data) {
    return request({
      url: `/api/admin/orders/${orderId}/ship/`,
      method: 'post',
      data
    })
  },

  refundOrder(orderId, data) {
    return request({
      url: `/api/admin/orders/${orderId}/refund/`,
      method: 'post',
      data
    })
  },

  updateOrderStatus(orderId, status) {
    return request({
      url: `/api/admin/orders/${orderId}/status/`,
      method: 'post',
      data: { status }
    })
  },

  // 疫苗证明管理
  getVaccineCertificateList(params) {
    return request({
      url: '/api/admin/vaccine-certificates/',
      method: 'get',
      params
    })
  },

  createVaccineCertificate(data) {
    return request({
      url: '/api/admin/vaccine-certificates/',
      method: 'post',
      data
    })
  },

  getVaccineCertificateDetail(id) {
    return request({
      url: `/api/admin/vaccine-certificates/${id}/`,
      method: 'get'
    })
  },

  updateVaccineCertificate(id, data) {
    return request({
      url: `/api/admin/vaccine-certificates/${id}/`,
      method: 'put',
      data
    })
  },

  deleteVaccineCertificate(id) {
    return request({
      url: `/api/admin/vaccine-certificates/${id}/`,
      method: 'delete'
    })
  },

  toggleVaccineCertificateStatus(id, isActive) {
    return request({
      url: `/api/admin/vaccine-certificates/${id}/toggle-status/`,
      method: 'patch',
      data: { is_active: isActive }
    })
  },

  getVaccineCertificatesByProduct(productId) {
    return request({
      url: `/api/admin/vaccine-certificates/by-product/${productId}/`,
      method: 'get'
    })
  }
}

export default adminApi

