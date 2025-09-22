<template>
  <div class="payment-result-page">
    <div class="container">
      <div class="result-container">
        <!-- 支付成功 -->
        <div v-if="isSuccess" class="result-success">
          <div class="success-icon">
            <el-icon size="80" color="#67c23a">
              <CircleCheck />
            </el-icon>
          </div>
          <h1 class="result-title">支付成功</h1>
          <p class="result-message">恭喜您，订单支付成功！我们将尽快为您发货。</p>
          
          <div class="order-info">
            <div class="info-row">
              <span class="label">订单号：</span>
              <span class="value">{{ orderInfo.order_number }}</span>
            </div>
            <div class="info-row">
              <span class="label">支付金额：</span>
              <span class="value amount">¥{{ orderInfo.amount }}</span>
            </div>
            <div class="info-row">
              <span class="label">支付方式：</span>
              <span class="value">{{ getPaymentMethodName(orderInfo.payment_method) }}</span>
            </div>
            <div class="info-row">
              <span class="label">支付时间：</span>
              <span class="value">{{ formatTime(orderInfo.pay_time) }}</span>
            </div>
          </div>
        </div>

        <!-- 支付失败 -->
        <div v-else class="result-failed">
          <div class="failed-icon">
            <el-icon size="80" color="#f56c6c">
              <CircleClose />
            </el-icon>
          </div>
          <h1 class="result-title">支付失败</h1>
          <p class="result-message">很抱歉，您的订单支付失败，请重新尝试支付。</p>
          
          <div class="order-info">
            <div class="info-row">
              <span class="label">订单号：</span>
              <span class="value">{{ orderInfo.order_number }}</span>
            </div>
            <div class="info-row">
              <span class="label">失败原因：</span>
              <span class="value">{{ failureReason }}</span>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="result-actions">
          <el-button
            v-if="isSuccess"
            type="primary"
            size="large"
            @click="goToOrderDetail"
          >
            查看订单详情
          </el-button>
          <el-button
            v-else
            type="primary"
            size="large"
            @click="retryPayment"
          >
            重新支付
          </el-button>
          
          <el-button
            size="large"
            @click="goToOrders"
          >
            我的订单
          </el-button>
          
          <el-button
            size="large"
            @click="goToHome"
          >
            返回首页
          </el-button>
        </div>

        <!-- 温馨提示 -->
        <div class="tips-section">
          <h3>温馨提示</h3>
          <ul v-if="isSuccess" class="tips-list">
            <li>订单支付成功后，我们将在24小时内为您发货</li>
            <li>您可以在"我的订单"中查看订单状态和物流信息</li>
            <li>如有任何问题，请联系客服：400-123-4567</li>
            <li>感谢您选择我们的宠物商店，祝您的宠物健康快乐！</li>
          </ul>
          <ul v-else class="tips-list">
            <li>请检查您的网络连接是否正常</li>
            <li>确认支付账户余额是否充足</li>
            <li>如多次支付失败，请联系客服：400-123-4567</li>
            <li>订单将为您保留24小时，请及时完成支付</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { CircleCheck, CircleClose } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()

// 响应式数据
const orderInfo = ref({
  order_number: '',
  amount: '0.00',
  pay_time: new Date()
})

const failureReason = ref('支付超时，请重新尝试')

// 计算属性
const isSuccess = computed(() => route.query.status === 'success')

// 格式化时间
const formatTime = (date) => {
  return new Date(date).toLocaleString('zh-CN')
}

// 获取支付方式名称
const getPaymentMethodName = (method) => {
  const methodMap = {
    'wechat': '微信支付',
    'alipay': '支付宝',
    'mock': '模拟支付'
  }
  return methodMap[method] || '未知支付方式'
}

// 跳转到订单详情
const goToOrderDetail = () => {
  router.push(`/order/${route.query.order_id}`)
}

// 重新支付
const retryPayment = () => {
  router.push(`/payment/${route.query.order_id}`)
}

// 跳转到我的订单
const goToOrders = () => {
  router.push('/orders')
}

// 返回首页
const goToHome = () => {
  router.push('/')
}

// 初始化数据
onMounted(() => {
  // 从URL参数获取订单信息
  orderInfo.value = {
    order_number: route.query.order_no || 'PET' + (route.query.order_id || Date.now()),
    amount: route.query.amount || '0.00',
    payment_method: route.query.payment_method || 'mock',
    pay_time: new Date()
  }
  
  // 根据不同的失败原因显示不同的提示
  if (!isSuccess.value) {
    const reasons = [
      '支付超时，请重新尝试',
      '账户余额不足',
      '银行卡信息有误',
      '网络连接异常',
      '支付密码错误'
    ]
    failureReason.value = reasons[Math.floor(Math.random() * reasons.length)]
  }
})
</script>

<style scoped>
.payment-result-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px 0;
}

.container {
  max-width: 600px;
  margin: 0 auto;
  padding: 0 20px;
}

.result-container {
  background: white;
  border-radius: 20px;
  padding: 50px 40px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.1);
  text-align: center;
}

.success-icon,
.failed-icon {
  margin-bottom: 30px;
}

.result-title {
  font-size: 2.5rem;
  margin-bottom: 20px;
  font-weight: bold;
}

.result-success .result-title {
  color: #67c23a;
}

.result-failed .result-title {
  color: #f56c6c;
}

.result-message {
  font-size: 1.2rem;
  color: #7f8c8d;
  margin-bottom: 40px;
  line-height: 1.6;
}

.order-info {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 25px;
  margin-bottom: 40px;
  text-align: left;
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  font-size: 1rem;
}

.info-row:last-child {
  margin-bottom: 0;
}

.label {
  color: #7f8c8d;
  font-weight: 500;
}

.value {
  color: #2c3e50;
  font-weight: 600;
}

.value.amount {
  color: #e74c3c;
  font-size: 1.3rem;
}

.result-actions {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-bottom: 40px;
}

.result-actions .el-button {
  padding: 15px 30px;
  font-size: 1.1rem;
  border-radius: 25px;
}

.tips-section {
  text-align: left;
  background: #f8f9fa;
  border-radius: 12px;
  padding: 25px;
}

.tips-section h3 {
  color: #2c3e50;
  margin-bottom: 20px;
  font-size: 1.2rem;
  text-align: center;
}

.tips-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.tips-list li {
  position: relative;
  padding-left: 25px;
  margin-bottom: 12px;
  color: #7f8c8d;
  line-height: 1.6;
}

.tips-list li:before {
  content: '•';
  position: absolute;
  left: 0;
  color: #409eff;
  font-weight: bold;
  font-size: 1.2rem;
}

.tips-list li:last-child {
  margin-bottom: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .result-container {
    padding: 30px 25px;
    margin: 0 15px;
  }
  
  .result-title {
    font-size: 2rem;
  }
  
  .result-message {
    font-size: 1.1rem;
  }
  
  .order-info {
    padding: 20px;
  }
  
  .info-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 5px;
  }
  
  .tips-section {
    padding: 20px;
  }
}

/* 动画效果 */
.result-container {
  animation: fadeInUp 0.6s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.success-icon,
.failed-icon {
  animation: scaleIn 0.5s ease-out 0.3s both;
}

@keyframes scaleIn {
  from {
    opacity: 0;
    transform: scale(0.5);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}
</style>
