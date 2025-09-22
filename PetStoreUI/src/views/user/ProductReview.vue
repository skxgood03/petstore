<template>
  <div class="product-review-page">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <h1>商品评价</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/orders' }">我的订单</el-breadcrumb-item>
          <el-breadcrumb-item>商品评价</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="review-container" v-loading="loading">
        <!-- 订单信息 -->
        <div class="order-info-section">
          <h2>订单信息</h2>
          <div class="order-card">
            <div class="order-header">
              <span class="order-number">订单号：{{ orderInfo.order_number }}</span>
              <span class="order-date">{{ formatDate(orderInfo.created_at) }}</span>
            </div>
          </div>
        </div>

        <!-- 待评价商品列表 -->
        <div class="products-section">
          <h2>待评价商品</h2>
          <div class="products-list">
            <div
              v-for="(item, index) in reviewItems"
              :key="item.id"
              class="product-review-item"
            >
              <div class="product-info">
                <img :src="item.product_image" :alt="item.product_name" class="product-image" />
                <div class="product-details">
                  <h3 class="product-name">{{ item.product_name }}</h3>
                  <div class="product-price">¥{{ item.price }} × {{ item.quantity }}</div>
                </div>
              </div>

              <div class="review-form">
                <!-- 评分 -->
                <div class="form-item">
                  <label>商品评分</label>
                  <el-rate
                    v-model="item.rating"
                    :colors="rateColors"
                    show-text
                    :texts="rateTexts"
                  />
                </div>

                <!-- 评价内容 -->
                <div class="form-item">
                  <label>评价内容</label>
                  <el-input
                    v-model="item.content"
                    type="textarea"
                    :rows="4"
                    placeholder="请分享您对商品的使用感受，帮助其他用户更好地了解商品"
                    maxlength="500"
                    show-word-limit
                  />
                </div>

                <!-- 上传图片 -->
                <div class="form-item">
                  <label>上传图片（可选）</label>
                  <el-upload
                    v-model:file-list="item.images"
                    :action="uploadAction"
                    list-type="picture-card"
                    :limit="5"
                    :on-preview="handlePictureCardPreview"
                    :on-remove="handleRemove"
                    :before-upload="beforeUpload"
                  >
                    <el-icon><Plus /></el-icon>
                  </el-upload>
                </div>

                <!-- 匿名评价 -->
                <div class="form-item">
                  <el-checkbox v-model="item.anonymous">匿名评价</el-checkbox>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 提交按钮 -->
        <div class="submit-section">
          <el-button size="large" @click="$router.back()">返回</el-button>
          <el-button
            type="primary"
            size="large"
            :loading="submitting"
            @click="submitReviews"
          >
            {{ submitting ? '提交中...' : '提交评价' }}
          </el-button>
        </div>
      </div>
    </div>

    <!-- 图片预览 -->
    <el-dialog v-model="previewVisible" title="图片预览">
      <img :src="previewImage" alt="预览图片" style="width: 100%" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import productApi from '@/api/product'

const router = useRouter()
const route = useRoute()

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const previewVisible = ref(false)
const previewImage = ref('')
const uploadAction = ref('/api/upload/') // 上传接口地址

const orderInfo = ref({
  id: '',
  order_number: '',
  created_at: ''
})

const reviewItems = ref([])

// 评分颜色和文本
const rateColors = ref(['#F7BA2A', '#F7BA2A', '#F7BA2A'])
const rateTexts = ref(['很差', '差', '一般', '好', '很好'])

// 获取订单和商品信息
const getOrderInfo = async () => {
  loading.value = true
  try {
    const orderId = route.params.orderId
    
    // 这里应该调用真实的API
    // const response = await orderApi.getOrderDetail(orderId)
    
    // 模拟数据
    orderInfo.value = {
      id: orderId,
      order_number: 'PET' + Date.now(),
      created_at: '2024-01-15T10:30:00Z'
    }
    
    reviewItems.value = [
      {
        id: 1,
        product_id: 301,
        product_name: '洁西 幼兔专属轻奢口粮 宠物兔饲料兔兔通用营养粮食2.5kg',
        product_image: 'https://images.unsplash.com/photo-1601758228041-f3b2795255f1?ixlib=rb-4.0.3&auto=format&fit=crop&w=200&q=80',
        price: '146.00',
        quantity: 1,
        rating: 5,
        content: '',
        images: [],
        anonymous: false
      }
    ]
  } catch (error) {
    console.error('获取订单信息失败:', error)
    ElMessage.error('获取订单信息失败')
  } finally {
    loading.value = false
  }
}

// 提交评价
const submitReviews = async () => {
  // 验证评价内容
  for (const item of reviewItems.value) {
    if (!item.rating) {
      ElMessage.warning('请为所有商品打分')
      return
    }
    if (!item.content.trim()) {
      ElMessage.warning('请填写评价内容')
      return
    }
  }

  submitting.value = true
  try {
    // 构建评价数据
    const reviewsData = reviewItems.value.map(item => ({
      product: item.product_id,
      order: orderInfo.value.id,
      rating: item.rating,
      content: item.content.trim(),
      images: item.images.map(img => img.url).filter(Boolean),
      anonymous: item.anonymous
    }))

    // 这里应该调用真实的API
    // await Promise.all(reviewsData.map(data => productApi.createReview(data)))
    
    // 模拟提交
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    ElMessage.success('评价提交成功，感谢您的反馈！')
    router.push('/orders')
  } catch (error) {
    console.error('提交评价失败:', error)
    ElMessage.error('提交评价失败，请重试')
  } finally {
    submitting.value = false
  }
}

// 图片预览
const handlePictureCardPreview = (file) => {
  previewImage.value = file.url
  previewVisible.value = true
}

// 删除图片
const handleRemove = (file, fileList) => {
  console.log('删除图片:', file)
}

// 上传前验证
const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB!')
    return false
  }
  return true
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

// 组件挂载时获取数据
onMounted(() => {
  getOrderInfo()
})
</script>

<style scoped>
.product-review-page {
  min-height: 100vh;
  background: #f8f9fa;
  padding: 20px 0;
}

.container {
  max-width: 900px;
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

.review-container > div {
  margin-bottom: 30px;
}

.review-container h2 {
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
}

.order-number {
  color: #2c3e50;
  font-weight: 600;
}

.order-date {
  color: #7f8c8d;
  font-size: 0.9rem;
}

/* 商品评价 */
.products-list {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.product-review-item {
  padding: 30px;
  border-bottom: 1px solid #f0f0f0;
}

.product-review-item:last-child {
  border-bottom: none;
}

.product-info {
  display: flex;
  align-items: center;
  margin-bottom: 25px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f5f5f5;
}

.product-image {
  width: 80px;
  height: 80px;
  border-radius: 12px;
  object-fit: cover;
  margin-right: 20px;
}

.product-details {
  flex: 1;
}

.product-name {
  font-size: 1.1rem;
  color: #2c3e50;
  margin-bottom: 8px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.product-price {
  color: #7f8c8d;
  font-size: 0.9rem;
}

.review-form {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.form-item label {
  font-weight: 600;
  color: #2c3e50;
  font-size: 0.95rem;
}

/* 提交按钮 */
.submit-section {
  display: flex;
  justify-content: center;
  gap: 20px;
  padding: 30px 0;
}

.submit-section .el-button {
  padding: 15px 40px;
  font-size: 1.1rem;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .container {
    padding: 0 15px;
  }
  
  .product-info {
    flex-direction: column;
    text-align: center;
    gap: 15px;
  }
  
  .product-image {
    margin-right: 0;
  }
  
  .order-header {
    flex-direction: column;
    gap: 10px;
    text-align: center;
  }
  
  .submit-section {
    flex-direction: column;
  }
  
  .submit-section .el-button {
    width: 100%;
  }
}

/* 上传组件样式调整 */
:deep(.el-upload--picture-card) {
  width: 80px;
  height: 80px;
}

:deep(.el-upload-list--picture-card .el-upload-list__item) {
  width: 80px;
  height: 80px;
}
</style>
