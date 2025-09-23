<template>
  <div class="vaccine-certificate-management">
    <div class="page-header">
      <h1>疫苗证明管理</h1>
      <el-button type="primary" @click="showCreateDialog">
        <el-icon><Plus /></el-icon>
        添加疫苗证明
      </el-button>
    </div>

    <!-- 搜索筛选 -->
    <div class="search-section">
      <el-form :model="searchForm" inline>
        <el-form-item label="疫苗名称">
          <el-input
            v-model="searchForm.vaccine_name"
            placeholder="请输入疫苗名称"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="商品名称">
          <el-input
            v-model="searchForm.product_name"
            placeholder="请输入商品名称"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.is_active" placeholder="请选择状态" clearable style="width: 120px">
            <el-option label="有效" :value="true" />
            <el-option label="无效" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 数据表格 -->
    <div class="table-section">
      <el-table
        :data="tableData"
        v-loading="loading"
        style="width: 100%"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="vaccine_name" label="疫苗名称" min-width="150" />
        <el-table-column prop="product_name" label="商品名称" min-width="150" />
        <el-table-column prop="vaccination_date" label="接种日期" width="120" />
        <el-table-column prop="expiry_date" label="有效期至" width="120" />
        <el-table-column prop="veterinarian" label="兽医师" width="120" />
        <el-table-column prop="clinic_name" label="诊所名称" min-width="150" />
        <el-table-column label="状态" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
              {{ scope.row.is_active ? '有效' : '无效' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="是否过期" width="100">
          <template #default="scope">
            <el-tag :type="isExpired(scope.row.expiry_date) ? 'danger' : 'success'">
              {{ isExpired(scope.row.expiry_date) ? '已过期' : '有效' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button size="small" @click="handleView(scope.row)">查看</el-button>
            <el-button size="small" type="primary" @click="handleEdit(scope.row)">编辑</el-button>
            <el-button
              size="small"
              :type="scope.row.is_active ? 'warning' : 'success'"
              @click="handleToggleStatus(scope.row)"
            >
              {{ scope.row.is_active ? '禁用' : '启用' }}
            </el-button>
            <el-button size="small" type="danger" @click="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-section">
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
    </div>

    <!-- 创建/编辑对话框 -->
    <el-dialog
      :title="dialogTitle"
      v-model="dialogVisible"
      width="600px"
      @close="resetForm"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="formRules"
        label-width="120px"
      >
        <el-form-item label="商品" prop="product">
          <el-select
            v-model="form.product"
            placeholder="请选择商品"
            style="width: 100%"
            filterable
            remote
            :remote-method="debouncedSearchProducts"
            :loading="productLoading"
            clearable
          >
            <el-option
              v-for="product in productOptions"
              :key="product.id"
              :label="`${product.name} (ID: ${product.id})`"
              :value="product.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="疫苗名称" prop="vaccine_name">
          <el-input v-model="form.vaccine_name" placeholder="请输入疫苗名称" />
        </el-form-item>
        <el-form-item label="接种日期" prop="vaccination_date">
          <el-date-picker
            v-model="form.vaccination_date"
            type="date"
            placeholder="请选择接种日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="有效期至" prop="expiry_date">
          <el-date-picker
            v-model="form.expiry_date"
            type="date"
            placeholder="请选择有效期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="兽医师" prop="veterinarian">
          <el-input v-model="form.veterinarian" placeholder="请输入兽医师姓名" />
        </el-form-item>
        <el-form-item label="诊所名称" prop="clinic_name">
          <el-input v-model="form.clinic_name" placeholder="请输入诊所名称" />
        </el-form-item>
        <el-form-item label="证书编号" prop="certificate_number">
          <el-input v-model="form.certificate_number" placeholder="请输入证书编号" />
        </el-form-item>
        <el-form-item label="发证机构" prop="issuing_authority">
          <el-input v-model="form.issuing_authority" placeholder="请输入发证机构" />
        </el-form-item>
        <el-form-item label="备注" prop="notes">
          <el-input
            v-model="form.notes"
            type="textarea"
            :rows="3"
            placeholder="请输入备注信息"
          />
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-switch
            v-model="form.is_active"
            active-text="有效"
            inactive-text="无效"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
            {{ isEdit ? '更新' : '创建' }}
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 查看详情对话框 -->
    <el-dialog
      title="疫苗证明详情"
      v-model="viewDialogVisible"
      width="500px"
    >
      <div class="detail-content" v-if="viewData">
        <div class="detail-item">
          <label>疫苗名称：</label>
          <span>{{ viewData.vaccine_name }}</span>
        </div>
        <div class="detail-item">
          <label>商品名称：</label>
          <span>{{ viewData.product_name }}</span>
        </div>
        <div class="detail-item">
          <label>接种日期：</label>
          <span>{{ viewData.vaccination_date }}</span>
        </div>
        <div class="detail-item">
          <label>有效期至：</label>
          <span>{{ viewData.expiry_date }}</span>
        </div>
        <div class="detail-item">
          <label>兽医师：</label>
          <span>{{ viewData.veterinarian }}</span>
        </div>
        <div class="detail-item">
          <label>诊所名称：</label>
          <span>{{ viewData.clinic_name }}</span>
        </div>
        <div class="detail-item">
          <label>证书编号：</label>
          <span>{{ viewData.certificate_number }}</span>
        </div>
        <div class="detail-item">
          <label>状态：</label>
          <el-tag :type="viewData.is_active ? 'success' : 'danger'">
            {{ viewData.is_active ? '有效' : '无效' }}
          </el-tag>
        </div>
        <div class="detail-item">
          <label>是否过期：</label>
          <el-tag :type="isExpired(viewData.expiry_date) ? 'danger' : 'success'">
            {{ isExpired(viewData.expiry_date) ? '已过期' : '有效' }}
          </el-tag>
        </div>
        <div class="detail-item" v-if="viewData.notes">
          <label>备注：</label>
          <span>{{ viewData.notes }}</span>
        </div>
        <div class="detail-item">
          <label>创建时间：</label>
          <span>{{ viewData.created_at }}</span>
        </div>
        <div class="detail-item">
          <label>更新时间：</label>
          <span>{{ viewData.updated_at }}</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import adminApi from '@/api/admin'

// 防抖函数
const debounce = (func, delay) => {
  let timeoutId
  return (...args) => {
    clearTimeout(timeoutId)
    timeoutId = setTimeout(() => func.apply(null, args), delay)
  }
}

// 响应式数据
const loading = ref(false)
const submitLoading = ref(false)
const productLoading = ref(false)
const tableData = ref([])
const selectedRows = ref([])
const dialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEdit = ref(false)
const viewData = ref(null)
const productOptions = ref([])

// 搜索表单
const searchForm = reactive({
  vaccine_name: '',
  product_name: '',
  is_active: null
})

// 分页
const pagination = reactive({
  page: 1,
  size: 20,
  total: 0
})

// 表单数据
const form = reactive({
  product: null,
  vaccine_name: '',
  vaccination_date: '',
  expiry_date: '',
  veterinarian: '',
  clinic_name: '',
  certificate_number: '',
  issuing_authority: '',
  notes: '',
  is_active: true
})

// 表单引用
const formRef = ref()

// 表单验证规则
const formRules = {
  product: [
    { required: true, message: '请选择商品', trigger: 'change' }
  ],
  vaccine_name: [
    { required: true, message: '请输入疫苗名称', trigger: 'blur' }
  ],
  vaccination_date: [
    { required: true, message: '请选择接种日期', trigger: 'change' }
  ],
  expiry_date: [
    { required: true, message: '请选择有效期', trigger: 'change' }
  ],
  veterinarian: [
    { required: true, message: '请输入兽医师姓名', trigger: 'blur' }
  ],
  clinic_name: [
    { required: true, message: '请输入诊所名称', trigger: 'blur' }
  ],
  certificate_number: [
    { required: true, message: '请输入证书编号', trigger: 'blur' }
  ],
  issuing_authority: [
    { required: true, message: '请输入发证机构', trigger: 'blur' }
  ]
}

// 计算属性
const dialogTitle = computed(() => {
  return isEdit.value ? '编辑疫苗证明' : '添加疫苗证明'
})

// 方法
const loadData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.size,
      ...searchForm
    }
    
    console.log('加载疫苗证明列表请求参数:', params)
    const response = await adminApi.getVaccineCertificateList(params)
    console.log('疫苗证明列表响应:', response)
    
    // 处理API响应结构 - 根据实际返回的数据结构调整
    if (response.success && response.data && response.data.certificates) {
      // 新的API响应结构: { success: true, data: { certificates: [...], total: ... } }
      tableData.value = response.data.certificates
      pagination.total = response.data.total || 0
    } else if (response.data && response.data.results) {
      // 旧的API响应结构: { data: { results: [...], count: ... } }
      tableData.value = response.data.results
      pagination.total = response.data.count || 0
    } else if (Array.isArray(response.data)) {
      // 直接数组响应
      tableData.value = response.data
      pagination.total = response.data.length
    } else if (Array.isArray(response)) {
      // 直接数组响应（无data包装）
      tableData.value = response
      pagination.total = response.length
    } else {
      console.warn('未识别的响应格式:', response)
      tableData.value = []
      pagination.total = 0
    }
    
    console.log('设置表格数据:', tableData.value)
    console.log('设置分页总数:', pagination.total)
  } catch (error) {
    console.error('加载疫苗证明列表失败:', error)
    ElMessage.error('加载数据失败')
    tableData.value = []
    pagination.total = 0
  } finally {
    loading.value = false
  }
}

const searchProducts = async (query) => {
  if (!query) {
    productOptions.value = []
    return
  }
  
  productLoading.value = true
  try {
    console.log('搜索商品请求:', query)
    const response = await adminApi.getProductList({ search: query, page_size: 50 })
    console.log('搜索商品响应:', response)
    
    // 确保正确处理API响应结构
    if (response && response.results && Array.isArray(response.results)) {
      productOptions.value = response.results
      console.log('设置商品选项:', response.results)
    } else if (response && response.data && response.data.results && Array.isArray(response.data.results)) {
      productOptions.value = response.data.results
      console.log('设置商品选项(data.results):', response.data.results)
    } else if (Array.isArray(response)) {
      productOptions.value = response
      console.log('设置商品选项(直接数组):', response)
    } else {
      console.warn('未识别的响应格式:', response)
      productOptions.value = []
    }
  } catch (error) {
    console.error('搜索商品失败:', error)
    productOptions.value = []
  } finally {
    productLoading.value = false
  }
}

// 创建防抖版本的搜索函数
const debouncedSearchProducts = debounce(searchProducts, 300)

const handleSearch = () => {
  pagination.page = 1
  loadData()
}

const resetSearch = () => {
  Object.assign(searchForm, {
    vaccine_name: '',
    product_name: '',
    is_active: null
  })
  handleSearch()
}

const handleSelectionChange = (selection) => {
  selectedRows.value = selection
}

const handleSizeChange = (size) => {
  pagination.size = size
  pagination.page = 1
  loadData()
}

const handleCurrentChange = (page) => {
  pagination.page = page
  loadData()
}

const showCreateDialog = () => {
  isEdit.value = false
  dialogVisible.value = true
  resetForm()
  // 确保商品列表已加载
  if (productOptions.value.length === 0) {
    loadInitialProducts()
  }
}

const handleView = (row) => {
  viewData.value = row
  viewDialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  dialogVisible.value = true
  
  // 填充表单数据
  Object.assign(form, {
    id: row.id,
    product: row.product,
    vaccine_name: row.vaccine_name,
    vaccination_date: row.vaccination_date,
    expiry_date: row.expiry_date,
    veterinarian: row.veterinarian,
    clinic_name: row.clinic_name,
    certificate_number: row.certificate_number,
    issuing_authority: row.issuing_authority || '',
    notes: row.notes,
    is_active: row.is_active
  })
  
  // 设置商品选项
  if (row.product_name) {
    productOptions.value = [{
      id: row.product,
      name: row.product_name
    }]
  }
}

const handleToggleStatus = async (row) => {
  try {
    await adminApi.toggleVaccineCertificateStatus(row.id, !row.is_active)
    ElMessage.success(`${!row.is_active ? '启用' : '禁用'}成功`)
    loadData()
  } catch (error) {
    console.error('切换状态失败:', error)
    ElMessage.error('操作失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除疫苗证明"${row.vaccine_name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await adminApi.deleteVaccineCertificate(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  try {
    await formRef.value.validate()
    
    submitLoading.value = true
    
    const formData = { ...form }
    
    // 格式化日期为 YYYY-MM-DD 格式
    if (formData.vaccination_date) {
      formData.vaccination_date = formatDate(formData.vaccination_date)
    }
    if (formData.expiry_date) {
      formData.expiry_date = formatDate(formData.expiry_date)
    }
    
    console.log('提交的表单数据:', formData)
    
    if (isEdit.value) {
      await adminApi.updateVaccineCertificate(form.id, formData)
      ElMessage.success('更新成功')
    } else {
      await adminApi.createVaccineCertificate(formData)
      ElMessage.success('创建成功')
    }
    
    dialogVisible.value = false
    loadData()
  } catch (error) {
    console.error('提交失败:', error)
    
    // 处理后端验证错误
    if (error.response && error.response.data && error.response.data.errors) {
      const errors = error.response.data.errors
      let errorMessage = '数据验证失败：\n'
      
      Object.keys(errors).forEach(field => {
        if (Array.isArray(errors[field])) {
          errorMessage += `${field}: ${errors[field].join(', ')}\n`
        }
      })
      
      ElMessage.error(errorMessage)
    } else {
      ElMessage.error('操作失败')
    }
  } finally {
    submitLoading.value = false
  }
}

// 日期格式化函数
const formatDate = (date) => {
  if (!date) return ''
  
  if (typeof date === 'string') {
    // 如果已经是字符串格式，检查是否符合 YYYY-MM-DD
    if (/^\d{4}-\d{2}-\d{2}$/.test(date)) {
      return date
    }
  }
  
  // 如果是 Date 对象或其他格式，转换为 YYYY-MM-DD
  const d = new Date(date)
  if (isNaN(d.getTime())) return ''
  
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  
  return `${year}-${month}-${day}`
}

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields()
  }
  
  Object.assign(form, {
    id: null,
    product: null,
    vaccine_name: '',
    vaccination_date: '',
    expiry_date: '',
    veterinarian: '',
    clinic_name: '',
    certificate_number: '',
    issuing_authority: '',
    notes: '',
    is_active: true
  })
  
  productOptions.value = []
  isEdit.value = false
}

const isExpired = (expiryDate) => {
  if (!expiryDate) return false
  return new Date(expiryDate) < new Date()
}

// 初始化商品列表
const loadInitialProducts = async () => {
  try {
    const response = await adminApi.getProductList({ page_size: 50 })
    // 确保正确处理API响应结构
    if (response.data && response.data.results) {
      productOptions.value = response.data.results
    } else if (Array.isArray(response.data)) {
      productOptions.value = response.data
    } else {
      productOptions.value = []
    }
  } catch (error) {
    console.error('加载商品列表失败:', error)
    productOptions.value = []
  }
}

// 生命周期
onMounted(() => {
  loadData()
  loadInitialProducts()
})
</script>

<style scoped>
.vaccine-certificate-management {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h1 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.search-section {
  background: #fff;
  padding: 20px;
  border-radius: 4px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.table-section {
  background: #fff;
  padding: 20px;
  border-radius: 4px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.pagination-section {
  margin-top: 20px;
  text-align: right;
}

.detail-content {
  padding: 10px 0;
}

.detail-item {
  display: flex;
  margin-bottom: 15px;
  align-items: center;
}

.detail-item label {
  width: 100px;
  font-weight: bold;
  color: #606266;
  flex-shrink: 0;
}

.detail-item span {
  flex: 1;
  color: #303133;
}
</style>