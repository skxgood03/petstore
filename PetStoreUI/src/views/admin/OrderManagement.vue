<template>
  <div class="order-management">
    <div class="page-header">
      <h1>订单管理</h1>
      <p>管理系统所有订单信息</p>
    </div>

    <!-- 搜索和操作栏 -->
    <el-card class="search-card">
      <div class="search-form">
        <el-form :model="searchForm" inline>
          <el-form-item label="订单号">
            <el-input 
              v-model="searchForm.order_id" 
              placeholder="请输入订单号"
              clearable
              style="width: 200px"
            />
          </el-form-item>
          <el-form-item label="用户名">
            <el-input 
              v-model="searchForm.username" 
              placeholder="请输入用户名"
              clearable
              style="width: 200px"
            />
          </el-form-item>
          <el-form-item label="订单状态">
            <el-select 
              v-model="searchForm.status" 
              placeholder="请选择状态"
              clearable
              style="width: 150px"
            >
              <el-option label="待支付" value="pending" />
              <el-option label="已支付" value="paid" />
              <el-option label="已发货" value="shipped" />
              <el-option label="已送达" value="delivered" />
              <el-option label="已取消" value="cancelled" />
              <el-option label="已退款" value="refunded" />
            </el-select>
          </el-form-item>
          <el-form-item label="创建时间">
            <el-date-picker
              v-model="searchForm.dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              style="width: 240px"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="resetSearch">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-card>

    <!-- 订单列表 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>订单列表</span>
          <div class="header-actions">
            <el-button @click="exportOrders">
              <el-icon><Download /></el-icon>
              导出订单
            </el-button>
          </div>
        </div>
      </template>

      <el-table 
        :data="orderList" 
        style="width: 100%" 
        v-loading="loading"
        :header-cell-style="{ background: '#f5f7fa', color: '#606266' }"
        row-key="id"
      >
        <el-table-column prop="id" label="订单号" width="120" />
        <el-table-column prop="user.username" label="用户" width="120">
          <template #default="{ row }">
            {{ row.user?.username || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="商品信息" min-width="200">
          <template #default="{ row }">
            <div class="order-products">
              <div 
                v-for="item in row.items?.slice(0, 2)" 
                :key="item.id"
                class="product-item"
              >
                <span class="product-name">{{ item.product_name || item.product_info?.name || '商品名称' }}</span>
                <span class="product-quantity">×{{ item.quantity }}</span>
              </div>
              <div v-if="row.items?.length > 2" class="more-products">
                还有{{ row.items.length - 2 }}件商品...
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="total_amount" label="订单金额" min-width="120">
          <template #default="{ row }">
            <span class="amount">¥{{ row.total_amount }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="订单状态" min-width="100">
          <template #default="{ row }">
            <el-tag :type="getOrderStatusType(row.status)">
              {{ getOrderStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="payment_method" label="支付方式" min-width="100">
          <template #default="{ row }">
            {{ getPaymentMethodText(row.payment_method) }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" min-width="150">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" min-width="150">
          <template #default="{ row }">
            {{ formatDate(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="300" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleViewDetail(row)">
              详情
            </el-button>
            <el-button 
              v-if="row.status === 'pending'" 
              type="primary" 
              size="small" 
              @click="handleStatusChange(row, 'paid')"
            >
              标记已支付
            </el-button>
            <el-button 
              v-if="row.status === 'paid'" 
              type="success" 
              size="small" 
              @click="handleShip(row)"
            >
              发货
            </el-button>
            <el-button 
              v-if="row.status === 'shipped'" 
              type="info" 
              size="small" 
              @click="handleStatusChange(row, 'delivered')"
            >
              标记已送达
            </el-button>
            <el-button 
              v-if="['paid', 'shipped'].includes(row.status)" 
              type="warning" 
              size="small" 
              @click="handleRefund(row)"
            >
              退款
            </el-button>
            <el-button 
              v-if="['pending', 'paid'].includes(row.status)" 
              type="danger" 
              size="small" 
              @click="handleStatusChange(row, 'cancelled')"
            >
              取消订单
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.size"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 订单详情对话框 -->
    <el-dialog
      title="订单详情"
      v-model="detailDialogVisible"
      width="800px"
    >
      <div v-if="selectedOrder" class="order-detail">
        <!-- 基本信息 -->
        <div class="detail-section">
          <h3>基本信息</h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="订单号">{{ selectedOrder.id }}</el-descriptions-item>
            <el-descriptions-item label="用户">{{ selectedOrder.user?.username }}</el-descriptions-item>
            <el-descriptions-item label="订单状态">
              <el-tag :type="getOrderStatusType(selectedOrder.status)">
                {{ getOrderStatusText(selectedOrder.status) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="支付方式">
              {{ getPaymentMethodText(selectedOrder.payment_method) }}
            </el-descriptions-item>
            <el-descriptions-item label="订单金额">
              <span class="amount">¥{{ selectedOrder.total_amount }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">
              {{ formatDate(selectedOrder.created_at) }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 收货地址 -->
        <div class="detail-section" v-if="selectedOrder.shipping_address">
          <h3>收货地址</h3>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="收货人">
              {{ selectedOrder.shipping_address.receiver_name }}
            </el-descriptions-item>
            <el-descriptions-item label="联系电话">
              {{ selectedOrder.shipping_address.receiver_phone }}
            </el-descriptions-item>
            <el-descriptions-item label="详细地址">
              {{ selectedOrder.shipping_address.full_address }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 商品清单 -->
        <div class="detail-section">
          <h3>商品清单</h3>
          <el-table :data="selectedOrder.items" border>
            <el-table-column prop="product_name" label="商品名称" />
            <el-table-column prop="price" label="单价" width="100">
              <template #default="{ row }">
                ¥{{ row.price }}
              </template>
            </el-table-column>
            <el-table-column prop="quantity" label="数量" width="80" />
            <el-table-column label="小计" width="100">
              <template #default="{ row }">
                ¥{{ row.subtotal }}
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </el-dialog>

    <!-- 发货对话框 -->
    <el-dialog
      title="订单发货"
      v-model="shipDialogVisible"
      width="500px"
    >
      <el-form :model="shipForm" :rules="shipRules" ref="shipFormRef" label-width="100px">
        <el-form-item label="订单号">
          <el-input v-model="shipForm.order_no" disabled />
        </el-form-item>
        <el-form-item label="物流公司" prop="shipping_company">
          <el-select v-model="shipForm.shipping_company" placeholder="请选择物流公司">
            <el-option label="顺丰速运" value="顺丰速运" />
            <el-option label="圆通速递" value="圆通速递" />
            <el-option label="中通快递" value="中通快递" />
            <el-option label="申通快递" value="申通快递" />
            <el-option label="韵达速递" value="韵达速递" />
            <el-option label="百世快递" value="百世快递" />
            <el-option label="德邦快递" value="德邦快递" />
          </el-select>
        </el-form-item>
        <el-form-item label="物流单号" prop="tracking_number">
          <el-input v-model="shipForm.tracking_number" placeholder="请输入物流单号" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="shipDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleConfirmShip" :loading="shipping">确认发货</el-button>
      </template>
    </el-dialog>

    <!-- 退款对话框 -->
    <el-dialog
      title="订单退款"
      v-model="refundDialogVisible"
      width="500px"
    >
      <el-form :model="refundForm" :rules="refundRules" ref="refundFormRef" label-width="100px">
        <el-form-item label="订单号">
          <el-input v-model="refundForm.order_no" disabled />
        </el-form-item>
        <el-form-item label="订单金额">
          <el-input v-model="refundForm.total_amount" disabled>
            <template #prepend>¥</template>
          </el-input>
        </el-form-item>
        <el-form-item label="退款金额" prop="refund_amount">
          <el-input v-model="refundForm.refund_amount" placeholder="请输入退款金额" type="number">
            <template #prepend>¥</template>
          </el-input>
        </el-form-item>
        <el-form-item label="退款原因" prop="refund_reason">
          <el-input 
            v-model="refundForm.refund_reason" 
            type="textarea" 
            :rows="3"
            placeholder="请输入退款原因"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="refundDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleConfirmRefund" :loading="refunding">确认退款</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import adminApi from '@/api/admin'

// 响应式数据
const loading = ref(false)
const orderList = ref([])
const detailDialogVisible = ref(false)
const selectedOrder = ref(null)

// 发货相关
const shipDialogVisible = ref(false)
const shipping = ref(false)
const shipFormRef = ref()
const shipForm = reactive({
  order_id: '',
  order_no: '',
  shipping_company: '',
  tracking_number: ''
})

// 退款相关
const refundDialogVisible = ref(false)
const refunding = ref(false)
const refundFormRef = ref()
const refundForm = reactive({
  order_id: '',
  order_no: '',
  total_amount: '',
  refund_amount: '',
  refund_reason: ''
})

// 搜索表单
const searchForm = reactive({
  order_id: '',
  username: '',
  status: '',
  dateRange: []
})

// 分页信息
const pagination = reactive({
  page: 1,
  size: 20,
  total: 0
})

// 获取订单列表
const getOrderList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.size,
      order_id: searchForm.order_id,
      username: searchForm.username,
      status: searchForm.status
    }

    // 处理日期范围
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.start_date = searchForm.dateRange[0]
      params.end_date = searchForm.dateRange[1]
    }
    
    const response = await adminApi.getOrderList(params)
    
    if (response.code === 200) {
      orderList.value = response.data.results || []
      pagination.total = response.data.count || 0
    }
  } catch (error) {
    console.error('获取订单列表失败:', error)
    ElMessage.error('获取订单列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索处理
const handleSearch = () => {
  pagination.page = 1
  getOrderList()
}

const resetSearch = () => {
  Object.assign(searchForm, {
    order_id: '',
    username: '',
    status: '',
    dateRange: []
  })
  handleSearch()
}

// 分页处理
const handleSizeChange = (val) => {
  pagination.size = val
  pagination.page = 1
  getOrderList()
}

const handleCurrentChange = (val) => {
  pagination.page = val
  getOrderList()
}

// 查看订单详情
const handleViewDetail = async (row) => {
  try {
    const response = await adminApi.getOrderDetail(row.id)
    if (response.code === 200) {
      selectedOrder.value = response.data
      detailDialogVisible.value = true
    }
  } catch (error) {
    console.error('获取订单详情失败:', error)
    ElMessage.error('获取订单详情失败')
  }
}

// 更改订单状态
const handleStatusChange = async (row, newStatus) => {
  const statusTexts = {
    paid: '已支付',
    shipped: '已发货',
    delivered: '已送达',
    cancelled: '已取消'
  }
  
  try {
    await ElMessageBox.confirm(
      `确定要将订单 "${row.id}" 状态更改为 "${statusTexts[newStatus]}" 吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await adminApi.updateOrderStatus(row.id, newStatus)
    
    ElMessage.success('订单状态更新成功')
    getOrderList()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('更新订单状态失败:', error)
      ElMessage.error('操作失败')
    }
  }
}

// 表单验证规则
const shipRules = {
  shipping_company: [
    { required: true, message: '请选择物流公司', trigger: 'change' }
  ],
  tracking_number: [
    { required: true, message: '请输入物流单号', trigger: 'blur' }
  ]
}

const refundRules = {
  refund_amount: [
    { required: true, message: '请输入退款金额', trigger: 'blur' },
    { 
      validator: (rule, value, callback) => {
        if (!value || value <= 0) {
          callback(new Error('退款金额必须大于0'))
        } else if (parseFloat(value) > parseFloat(refundForm.total_amount)) {
          callback(new Error('退款金额不能超过订单金额'))
        } else {
          callback()
        }
      }, 
      trigger: 'blur' 
    }
  ],
  refund_reason: [
    { required: true, message: '请输入退款原因', trigger: 'blur' }
  ]
}

// 发货处理
const handleShip = (row) => {
  shipForm.order_id = row.id
  shipForm.order_no = row.order_no || row.id
  shipForm.shipping_company = ''
  shipForm.tracking_number = ''
  shipDialogVisible.value = true
}

const handleConfirmShip = async () => {
  if (!shipFormRef.value) return
  
  try {
    await shipFormRef.value.validate()
    shipping.value = true
    
    await adminApi.shipOrder(shipForm.order_id, {
      shipping_company: shipForm.shipping_company,
      tracking_number: shipForm.tracking_number
    })
    
    ElMessage.success('发货成功')
    shipDialogVisible.value = false
    getOrderList()
  } catch (error) {
    console.error('发货失败:', error)
    ElMessage.error('发货失败')
  } finally {
    shipping.value = false
  }
}

// 退款处理
const handleRefund = (row) => {
  refundForm.order_id = row.id
  refundForm.order_no = row.order_no || row.id
  refundForm.total_amount = row.total_amount
  refundForm.refund_amount = row.total_amount
  refundForm.refund_reason = ''
  refundDialogVisible.value = true
}

const handleConfirmRefund = async () => {
  if (!refundFormRef.value) return
  
  try {
    await refundFormRef.value.validate()
    refunding.value = true
    
    await adminApi.refundOrder(refundForm.order_id, {
      refund_amount: refundForm.refund_amount,
      refund_reason: refundForm.refund_reason
    })
    
    ElMessage.success('退款成功')
    refundDialogVisible.value = false
    getOrderList()
  } catch (error) {
    console.error('退款失败:', error)
    ElMessage.error('退款失败')
  } finally {
    refunding.value = false
  }
}

// 导出订单
const exportOrders = async () => {
  try {
    ElMessage.info('正在导出订单数据...')
    const response = await adminApi.exportOrders(searchForm)
    
    // 创建下载链接
    const blob = new Blob([response.data], { 
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' 
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `订单数据_${new Date().toISOString().slice(0, 10)}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    
    ElMessage.success('订单数据导出成功')
  } catch (error) {
    console.error('导出订单失败:', error)
    ElMessage.error('导出失败')
  }
}

// 工具函数
const getOrderStatusType = (status) => {
  const statusMap = {
    pending: 'warning',
    paid: 'success',
    shipped: 'info',
    delivered: 'success',
    cancelled: 'danger',
    refunded: 'warning'
  }
  return statusMap[status] || 'info'
}

const getOrderStatusText = (status) => {
  const statusMap = {
    pending: '待支付',
    paid: '已支付',
    shipped: '已发货',
    delivered: '已送达',
    cancelled: '已取消',
    refunded: '已退款'
  }
  return statusMap[status] || '未知'
}

const getPaymentMethodText = (method) => {
  const methodMap = {
    alipay: '支付宝',
    wechat: '微信支付',
    bank: '银行卡',
    cash: '货到付款'
  }
  return methodMap[method] || '-'
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 组件挂载
onMounted(() => {
  getOrderList()
})
</script>

<style scoped>
.order-management {
  padding: 0;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.page-header p {
  color: #909399;
  margin: 0;
}

.search-card {
  margin-bottom: 24px;
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.search-form {
  padding: 0;
}

.table-card {
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header span {
  font-weight: 600;
  color: #303133;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.el-table .el-button {
  margin-right: 8px;
  margin-bottom: 4px;
}

.el-table .el-button:last-child {
  margin-right: 0;
}

.order-products {
  line-height: 1.4;
}

.product-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
}

.product-name {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.product-quantity {
  color: #909399;
  margin-left: 8px;
}

.more-products {
  color: #909399;
  font-size: 12px;
}

.amount {
  font-weight: 600;
  color: #e6a23c;
}

.pagination-container {
  margin-top: 20px;
  text-align: right;
}

.order-detail {
  max-height: 600px;
  overflow-y: auto;
}

.detail-section {
  margin-bottom: 24px;
}

.detail-section h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .search-form .el-form {
    flex-direction: column;
  }
  
  .search-form .el-form-item {
    margin-right: 0;
    margin-bottom: 16px;
  }
  
  .card-header {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
  
  .header-actions {
    justify-content: center;
  }
  
  .pagination-container {
    text-align: center;
  }
}
</style>

