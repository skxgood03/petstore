import request from '@/utils/request'

const addressApi = {
  // 获取收货地址列表
  getAddresses() {
    return request({
      url: '/api/addresses/',
      method: 'get'
    })
  },

  // 获取收货地址列表 (别名方法)
  getAddressList() {
    return request({
      url: '/api/addresses/',
      method: 'get'
    })
  },

  // 创建收货地址
  createAddress(data) {
    return request({
      url: '/api/addresses/',
      method: 'post',
      data
    })
  },

  // 更新收货地址
  updateAddress(id, data) {
    return request({
      url: `/api/addresses/${id}/`,
      method: 'put',
      data
    })
  },

  // 删除收货地址
  deleteAddress(id) {
    return request({
      url: `/api/addresses/${id}/`,
      method: 'delete'
    })
  }
}

export default addressApi
