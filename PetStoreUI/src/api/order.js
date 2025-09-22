import request from '@/utils/request'

const orderApi = {
  // 获取订单列表
  getOrders(params) {
    return request({
      url: '/api/orders/',
      method: 'get',
      params
    })
  },

  // 获取订单详情
  getOrderDetail(id) {
    return request({
      url: `/api/orders/${id}/`,
      method: 'get'
    })
  },

  // 创建订单
  createOrder(data) {
    return request({
      url: '/api/orders/create/',
      method: 'post',
      data
    })
  },

  // 支付订单
  payOrder(orderId, paymentData) {
    return request({
      url: `/api/orders/${orderId}/pay/`,
      method: 'post',
      data: paymentData
    })
  },

  // 模拟支付
  simulatePayment(orderId, paymentMethod) {
    return request({
      url: `/api/orders/${orderId}/simulate-payment/`,
      method: 'post',
      data: { payment_method: paymentMethod }
    })
  },

  // 获取支付信息
  getPaymentInfo(orderId) {
    return request({
      url: `/api/orders/${orderId}/payment-info/`,
      method: 'get'
    })
  },

  // 取消订单
  cancelOrder(orderId) {
    return request({
      url: `/api/orders/${orderId}/cancel/`,
      method: 'post'
    })
  },

  // 确认收货
  confirmOrder(orderId) {
    return request({
      url: `/api/orders/${orderId}/confirm/`,
      method: 'post'
    })
  },

  // 申请退款
  requestRefund(orderId, refundData) {
    return request({
      url: `/api/orders/${orderId}/request-refund/`,
      method: 'post',
      data: refundData
    })
  }
}

export default orderApi
