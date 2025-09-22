<template>
  <div class="product-management">
    <div class="page-header">
      <h1>商品管理</h1>
      <p>管理系统所有商品信息</p>
    </div>

    <!-- 搜索和操作栏 -->
    <el-card class="search-card">
      <div class="search-form">
        <el-form :model="searchForm" inline>
          <el-form-item label="商品名称">
            <el-input 
              v-model="searchForm.name" 
              placeholder="请输入商品名称"
              clearable
              style="width: 200px"
            />
          </el-form-item>
          <el-form-item label="商品分类">
            <el-select 
              v-model="searchForm.category" 
              placeholder="请选择分类"
              clearable
              style="width: 150px"
            >
              <el-option 
                v-for="category in categories" 
                :key="category.id" 
                :label="category.name" 
                :value="category.id" 
              />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="resetSearch">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-card>

    <!-- 商品列表 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>商品列表</span>
          <div class="header-actions">
            <el-button type="success" @click="handleAdd">
              <el-icon><Plus /></el-icon>
              添加商品
            </el-button>
            <el-button @click="exportProducts">
              <el-icon><Download /></el-icon>
              导出商品
            </el-button>
          </div>
        </div>
      </template>

      <el-table 
        :data="productList" 
        style="width: 100%" 
        v-loading="loading"
        :header-cell-style="{ background: '#f5f7fa', color: '#606266' }"
      >
        <el-table-column label="商品图片" width="100">
          <template #default="{ row }">
            <el-image
              v-if="row.main_image || (row.images && row.images.length > 0)"
              :src="row.main_image || row.images[0].image"
              fit="cover"
              class="product-image"
            >
              <template #error>
                <div class="image-slot">
                  <el-icon><Picture /></el-icon>
                </div>
              </template>
            </el-image>
            <div v-else class="image-slot">
              <el-icon><Picture /></el-icon>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="商品名称" min-width="150" />
        <el-table-column prop="category.name" label="分类" min-width="100">
          <template #default="{ row }">
            {{ row.category?.name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="price" label="价格" min-width="100">
          <template #default="{ row }">
            <div>
              <span class="price">¥{{ row.price }}</span>
              <div v-if="row.original_price" class="original-price">
                原价: ¥{{ row.original_price }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" min-width="80">
          <template #default="{ row }">
            <span :class="{ 'low-stock': row.stock < 10 }">{{ row.stock }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="sales_count" label="销量" min-width="80" />
        <el-table-column prop="is_active" label="状态" min-width="100">
          <template #default="{ row }">
            <div>
              <el-tag :type="row.is_active ? 'success' : 'danger'">
                {{ row.is_active ? '上架' : '下架' }}
              </el-tag>
              <el-tag v-if="row.is_featured" type="warning" size="small" style="margin-left: 5px;">
                推荐
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" min-width="150">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="220" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button 
              :type="row.is_active ? 'warning' : 'success'" 
              size="small" 
              @click="handleToggleStatus(row)"
            >
              {{ row.is_active ? '下架' : '上架' }}
            </el-button>
            <el-button type="danger" size="small" @click="handleDelete(row)">
              删除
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

    <!-- 添加/编辑商品对话框 -->
    <el-dialog
      :title="dialogTitle"
      v-model="dialogVisible"
      width="800px"
      :before-close="handleDialogClose"
    >
      <el-form
        ref="productFormRef"
        :model="productForm"
        :rules="productRules"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="商品名称" prop="name">
              <el-input v-model="productForm.name" placeholder="请输入商品名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品分类" prop="category">
              <el-select 
                v-model="productForm.category" 
                placeholder="请选择分类"
                style="width: 100%"
              >
                <el-option 
                  v-for="category in categories" 
                  :key="category.id" 
                  :label="category.name" 
                  :value="category.id" 
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="商品价格" prop="price">
              <el-input 
                v-model="productForm.price" 
                placeholder="请输入价格"
                type="number"
                step="0.01"
              >
                <template #prefix>¥</template>
              </el-input>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="原价" prop="original_price">
              <el-input 
                v-model="productForm.original_price" 
                placeholder="请输入原价（可选）"
                type="number"
                step="0.01"
              >
                <template #prefix>¥</template>
              </el-input>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="库存数量" prop="stock">
              <el-input 
                v-model="productForm.stock" 
                placeholder="请输入库存"
                type="number"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="商品状态">
              <el-switch 
                v-model="productForm.is_active"
                active-text="上架"
                inactive-text="下架"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="主图URL" prop="main_image">
              <el-input 
                v-model="productForm.main_image" 
                placeholder="请输入主图URL"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="推荐商品">
              <el-switch 
                v-model="productForm.is_featured"
                active-text="推荐"
                inactive-text="普通"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="商品描述" prop="description">
          <el-input 
            v-model="productForm.description" 
            type="textarea" 
            :rows="4"
            placeholder="请输入商品描述"
          />
        </el-form-item>

        <el-form-item label="商品图片" prop="images">
          <el-upload
            ref="uploadRef"
            :file-list="fileList"
            :on-change="handleImageChange"
            :on-remove="handleImageRemove"
            :before-upload="beforeImageUpload"
            :auto-upload="false"
            list-type="picture-card"
            multiple
            :limit="5"
          >
            <el-icon><Plus /></el-icon>
            <template #tip>
              <div class="el-upload__tip">
                支持 jpg/png 文件，且不超过 2MB，最多上传5张图片
              </div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Download, Picture } from '@element-plus/icons-vue'
import adminApi from '@/api/admin'

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const productList = ref([])
const categories = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const productFormRef = ref()
const uploadRef = ref()
const fileList = ref([])

// 搜索表单
const searchForm = reactive({
  name: '',
  category: ''
})

// 分页信息
const pagination = reactive({
  page: 1,
  size: 20,
  total: 0
})

// 商品表单
const productForm = reactive({
  id: null,
  name: '',
  category: '',
  price: '',
  original_price: '',
  stock: '',
  description: '',
  main_image: '',
  is_active: true,
  is_featured: false,
  images: []
})

// 表单验证规则
const productRules = {
  name: [
    { required: true, message: '请输入商品名称', trigger: 'blur' },
    { min: 2, max: 100, message: '商品名称长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择商品分类', trigger: 'change' }
  ],
  price: [
    { required: true, message: '请输入商品价格', trigger: 'blur' },
    { pattern: /^\d+(\.\d{1,2})?$/, message: '请输入正确的价格格式', trigger: 'blur' }
  ],
  original_price: [
    { pattern: /^\d+(\.\d{1,2})?$/, message: '请输入正确的价格格式', trigger: 'blur' }
  ],
  main_image: [
    { type: 'url', message: '请输入有效的URL', trigger: 'blur' }
  ],
  stock: [
    { required: true, message: '请输入库存数量', trigger: 'blur' },
    { pattern: /^\d+$/, message: '库存数量必须为正整数', trigger: 'blur' }
  ],
  description: [
    { max: 1000, message: '商品描述不能超过1000个字符', trigger: 'blur' }
  ]
}

// 计算属性
const dialogTitle = computed(() => isEdit.value ? '编辑商品' : '添加商品')

// 获取商品分类
const getCategories = async () => {
  try {
    const response = await adminApi.getCategoryList()
    categories.value = response || []
  } catch (error) {
    console.error('获取商品分类失败:', error)
  }
}

// 获取商品列表
const getProductList = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.size,
      name: searchForm.name,
      category: searchForm.category
    }
    
    const response = await adminApi.getProductList(params)
    
    productList.value = response.results || []
    pagination.total = response.count || 0
  } catch (error) {
    console.error('获取商品列表失败:', error)
    ElMessage.error('获取商品列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索处理
const handleSearch = () => {
  pagination.page = 1
  getProductList()
}

const resetSearch = () => {
  Object.assign(searchForm, {
    name: '',
    category: ''
  })
  pagination.page = 1
  getProductList()
}

// 分页处理
const handleSizeChange = (val) => {
  pagination.size = val
  pagination.page = 1
  getProductList()
}

const handleCurrentChange = (val) => {
  pagination.page = val
  getProductList()
}

// 添加商品
const handleAdd = () => {
  isEdit.value = false
  resetProductForm()
  dialogVisible.value = true
}

// 编辑商品
const handleEdit = (row) => {
  isEdit.value = true
  Object.assign(productForm, {
    id: row.id,
    name: row.name,
    category: row.category?.id,
    price: row.price,
    original_price: row.original_price,
    stock: row.stock,
    description: row.description,
    main_image: row.main_image,
    is_active: row.is_active,
    is_featured: row.is_featured
  })
  
  // 设置图片列表
  fileList.value = (row.images || []).map((img, index) => ({
    uid: index,
    name: `image_${index}`,
    url: img.image,
    status: 'success'
  }))
  
  dialogVisible.value = true
}

// 切换商品状态
const handleToggleStatus = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要${row.is_active ? '下架' : '上架'}商品 "${row.name}" 吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await adminApi.toggleProductStatus(row.id, !row.is_active)
    
    ElMessage.success(`商品${row.is_active ? '下架' : '上架'}成功`)
    getProductList()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('切换商品状态失败:', error)
      ElMessage.error('操作失败')
    }
  }
}

// 删除商品
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除商品 "${row.name}" 吗？此操作不可恢复！`,
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'error'
      }
    )
    
    await adminApi.deleteProduct(row.id)
    
    ElMessage.success('删除成功')
    getProductList()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除商品失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 图片上传处理
const handleImageChange = (file, fileList) => {
  // 这里可以添加图片预览逻辑
}

const handleImageRemove = (file, fileList) => {
  // 移除图片
}

const beforeImageUpload = (file) => {
  const isJPG = file.type === 'image/jpeg' || file.type === 'image/png'
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isJPG) {
    ElMessage.error('上传图片只能是 JPG/PNG 格式!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('上传图片大小不能超过 2MB!')
    return false
  }
  return true
}

// 导出商品
const exportProducts = async () => {
  try {
    ElMessage.info('正在导出商品数据...')
    const response = await adminApi.exportProducts(searchForm)
    
    // 创建下载链接
    const blob = new Blob([response.data], { 
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' 
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `商品数据_${new Date().toISOString().slice(0, 10)}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    
    ElMessage.success('商品数据导出成功')
  } catch (error) {
    console.error('导出商品失败:', error)
    ElMessage.error('导出失败')
  }
}

// 提交表单
const handleSubmit = async () => {
  if (!productFormRef.value) return
  
  try {
    await productFormRef.value.validate()
    submitting.value = true
    
    // 准备提交数据（使用JSON格式，因为后端使用URLField）
    const submitData = {
      name: productForm.name,
      category: productForm.category,
      description: productForm.description,
      price: productForm.price,
      original_price: productForm.original_price || null,
      stock: productForm.stock,
      main_image: productForm.main_image,
      is_active: productForm.is_active,
      is_featured: productForm.is_featured
    }
    
    if (isEdit.value) {
      await adminApi.updateProduct(productForm.id, submitData)
    } else {
      await adminApi.createProduct(submitData)
    }
    
    ElMessage.success(`${isEdit.value ? '更新' : '创建'}商品成功`)
    dialogVisible.value = false
    getProductList()
  } catch (error) {
    console.error('提交商品信息失败:', error)
    ElMessage.error('操作失败')
  } finally {
    submitting.value = false
  }
}

// 对话框关闭处理
const handleDialogClose = (done) => {
  ElMessageBox.confirm('确定要关闭吗？未保存的更改将丢失。')
    .then(() => {
      done()
    })
    .catch(() => {})
}

// 重置商品表单
const resetProductForm = () => {
  Object.assign(productForm, {
    id: null,
    name: '',
    category: '',
    price: '',
    original_price: '',
    stock: '',
    description: '',
    main_image: '',
    is_active: true,
    is_featured: false,
    images: []
  })
  
  fileList.value = []
  
  if (productFormRef.value) {
    productFormRef.value.resetFields()
  }
}

// 工具函数
const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 组件挂载
onMounted(() => {
  getCategories()
  getProductList()
})
</script>

<style scoped>
.product-management {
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

.product-image {
  width: 60px;
  height: 60px;
  border-radius: 6px;
}

.image-slot {
  width: 60px;
  height: 60px;
  border-radius: 6px;
  background-color: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #909399;
  font-size: 20px;
}

.price {
  font-weight: 600;
  color: #e6a23c;
}

.low-stock {
  color: #f56c6c;
  font-weight: bold;
}

.original-price {
  font-size: 12px;
  color: #909399;
  text-decoration: line-through;
}

.pagination-container {
  margin-top: 20px;
  text-align: right;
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

