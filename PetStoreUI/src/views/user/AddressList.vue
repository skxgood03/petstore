<template>
  <div class="address-list-page">
    <!-- 顶部导航栏 -->
    <AppHeader />
    
    <div class="container">
      <div class="page-header">
        <h1>收货地址</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>收货地址</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="address-container" v-loading="loading">
        <!-- 添加地址按钮 -->
        <div class="add-address-section">
          <el-button type="primary" @click="showAddDialog" :icon="Plus">
            添加新地址
          </el-button>
        </div>

        <!-- 地址列表 -->
        <div v-if="addresses.length > 0" class="address-list">
          <div
            v-for="address in addresses"
            :key="address.id"
            class="address-item"
            :class="{ 'is-default': address.is_default }"
          >
            <div class="address-content">
              <div class="address-header">
                <div class="contact-info">
                  <span class="name">{{ address.receiver_name || address.contact_name }}</span>
                  <span class="phone">{{ address.receiver_phone || address.phone }}</span>
                  <el-tag v-if="address.is_default" type="primary" size="small">默认</el-tag>
                </div>
              </div>
              
              <div class="address-detail">
                {{ address.province }} {{ address.city }} {{ address.district }} {{ address.detail_address || address.detail }}
              </div>
              
              <div class="address-actions">
                <el-button type="text" @click="editAddress(address)">编辑</el-button>
                <el-button
                  v-if="!address.is_default"
                  type="text"
                  @click="setDefault(address.id)"
                >
                  设为默认
                </el-button>
                <el-button
                  type="text"
                  class="delete-btn"
                  @click="deleteAddress(address.id)"
                  :disabled="address.is_default"
                >
                  删除
                </el-button>
              </div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-else class="empty-state">
          <el-empty description="暂无收货地址">
            <el-button type="primary" @click="showAddDialog">添加地址</el-button>
          </el-empty>
        </div>
      </div>
    </div>

    <!-- 添加/编辑地址对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑地址' : '添加地址'"
      width="500px"
      @close="resetForm"
    >
      <el-form
        ref="addressFormRef"
        :model="addressForm"
        :rules="addressRules"
        label-width="80px"
      >
        <el-form-item label="联系人" prop="receiver_name">
          <el-input
            v-model="addressForm.receiver_name"
            placeholder="请输入联系人姓名"
          />
        </el-form-item>

        <el-form-item label="手机号" prop="receiver_phone">
          <el-input
            v-model="addressForm.receiver_phone"
            placeholder="请输入手机号"
          />
        </el-form-item>

        <el-form-item label="省份" prop="province">
          <el-input
            v-model="addressForm.province"
            placeholder="请输入省份"
          />
        </el-form-item>

        <el-form-item label="城市" prop="city">
          <el-input
            v-model="addressForm.city"
            placeholder="请输入城市"
          />
        </el-form-item>

        <el-form-item label="区县" prop="district">
          <el-input
            v-model="addressForm.district"
            placeholder="请输入区县"
          />
        </el-form-item>

        <el-form-item label="详细地址" prop="detail_address">
          <el-input
            v-model="addressForm.detail_address"
            type="textarea"
            :rows="3"
            placeholder="请输入详细地址"
          />
        </el-form-item>

        <el-form-item>
          <el-checkbox v-model="addressForm.is_default">设为默认地址</el-checkbox>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ isEdit ? '更新' : '添加' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import AppHeader from '@/components/Layout/AppHeader.vue'
import addressApi from '@/api/address'

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const addresses = ref([])
const addressFormRef = ref()

// 地区数据已移除，改为用户自由输入

// 表单数据
const addressForm = reactive({
  id: null,
  receiver_name: '',
  receiver_phone: '',
  province: '',
  city: '',
  district: '',
  detail_address: '',
  is_default: false
})

// 表单验证规则
const addressRules = {
  receiver_name: [
    { required: true, message: '请输入联系人姓名', trigger: 'blur' },
    { min: 2, max: 10, message: '联系人姓名长度在2到10个字符', trigger: 'blur' }
  ],
  receiver_phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号格式', trigger: 'blur' }
  ],
  province: [
    { required: true, message: '请输入省份', trigger: 'blur' }
  ],
  city: [
    { required: true, message: '请输入城市', trigger: 'blur' }
  ],
  district: [
    { required: true, message: '请输入区县', trigger: 'blur' }
  ],
  detail_address: [
    { required: true, message: '请输入详细地址', trigger: 'blur' },
    { min: 5, max: 100, message: '详细地址长度在5到100个字符', trigger: 'blur' }
  ]
}

// 获取地址列表
const getAddresses = async () => {
  loading.value = true
  try {
    const response = await addressApi.getAddresses()
    addresses.value = response.results || response.data || response
  } catch (error) {
    console.error('获取地址列表失败:', error)
    ElMessage.error('获取地址列表失败')
  } finally {
    loading.value = false
  }
}

// 显示添加对话框
const showAddDialog = () => {
  isEdit.value = false
  dialogVisible.value = true
}

// 编辑地址
const editAddress = (address) => {
  isEdit.value = true
  Object.assign(addressForm, address)
  dialogVisible.value = true
}

// 省份和城市变化处理函数已移除，改为用户自由输入

// 提交表单
const handleSubmit = async () => {
  if (!addressFormRef.value) return

  try {
    await addressFormRef.value.validate()
    submitting.value = true

    if (isEdit.value) {
      // 更新地址
      await addressApi.updateAddress(addressForm.id, addressForm)
      ElMessage.success('地址更新成功')
    } else {
      // 添加地址
      await addressApi.createAddress(addressForm)
      ElMessage.success('地址添加成功')
    }

    dialogVisible.value = false
    resetForm()
    // 重新获取地址列表
    getAddresses()
  } catch (error) {
    console.error('操作失败:', error)
    ElMessage.error(isEdit.value ? '地址更新失败' : '地址添加失败')
  } finally {
    submitting.value = false
  }
}

// 设为默认地址
const setDefault = async (addressId) => {
  try {
    // 取消其他地址的默认状态
    addresses.value.forEach(addr => {
      addr.is_default = addr.id === addressId
    })
    ElMessage.success('默认地址设置成功')
  } catch (error) {
    console.error('设置默认地址失败:', error)
    ElMessage.error('设置默认地址失败')
  }
}

// 删除地址
const deleteAddress = async (addressId) => {
  try {
    await ElMessageBox.confirm('确定要删除这个地址吗？', '删除地址', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await addressApi.deleteAddress(addressId)
    ElMessage.success('地址删除成功')
    // 重新获取地址列表
    getAddresses()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除地址失败:', error)
      ElMessage.error('删除地址失败')
    }
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(addressForm, {
    id: null,
    receiver_name: '',
    receiver_phone: '',
    province: '',
    city: '',
    district: '',
    detail_address: '',
    is_default: false
  })
}

// 组件挂载时获取数据
onMounted(() => {
  getAddresses()
})
</script>

<style scoped>
.address-list-page {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.address-list-page .container {
  padding-top: 20px;
}

.container {
  max-width: 800px;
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

.address-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.add-address-section {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  text-align: center;
}

.address-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.address-item {
  background: white;
  border: 1px solid #eee;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.address-item:hover {
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.address-item.is-default {
  border-color: #409eff;
}

.address-content {
  padding: 20px;
}

.address-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.contact-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.name {
  font-size: 16px;
  font-weight: 500;
  color: #2c3e50;
}

.phone {
  color: #7f8c8d;
}

.address-detail {
  color: #2c3e50;
  line-height: 1.5;
  margin-bottom: 15px;
}

.address-actions {
  display: flex;
  gap: 15px;
}

.delete-btn {
  color: #f56c6c !important;
}

.delete-btn:hover {
  color: #f56c6c !important;
}

.empty-state {
  background: white;
  padding: 60px 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  text-align: center;
}

@media (max-width: 768px) {
  .contact-info {
    flex-direction: column;
    align-items: flex-start;
    gap: 5px;
  }
  
  .address-actions {
    flex-wrap: wrap;
    gap: 10px;
  }
}
</style>
