<template>
  <div class="banner-management">
    <div class="page-header">
      <h1>轮播图管理</h1>
      <p>管理首页轮播图</p>
    </div>

    <!-- 搜索和操作栏 -->
    <el-card class="search-card">
      <div class="search-form">
        <el-form :model="searchForm" inline>
          <el-form-item label="标题">
            <el-input 
              v-model="searchForm.title" 
              placeholder="请输入标题"
              clearable
              style="width: 200px"
            />
          </el-form-item>
          <el-form-item label="状态">
            <el-select 
              v-model="searchForm.status" 
              placeholder="请选择状态"
              clearable
              style="width: 120px"
            >
              <el-option label="启用" value="active" />
              <el-option label="禁用" value="inactive" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="resetSearch">重置</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-card>

    <!-- 轮播图列表 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>轮播图列表</span>
          <el-button type="primary" @click="showAddDialog" :icon="Plus">
            添加轮播图
          </el-button>
        </div>
      </template>

      <el-table 
        :data="banners" 
        v-loading="loading"
        style="width: 100%"
        :default-sort="{ prop: 'sort_order', order: 'ascending' }"
      >
        <el-table-column prop="id" label="ID" width="80" />
        
        <el-table-column prop="image" label="图片" width="120">
          <template #default="{ row }">
            <el-image
              :src="row.image"
              :preview-src-list="[row.image]"
              fit="cover"
              style="width: 80px; height: 45px; border-radius: 4px;"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="title" label="标题" min-width="200" />
        
        <el-table-column prop="link_url" label="链接" min-width="200" show-overflow-tooltip />
        
        <el-table-column prop="sort_order" label="排序" width="100" sortable />
        
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_active"
              @change="toggleStatus(row)"
              :loading="row.statusLoading"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="editBanner(row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" @click="deleteBanner(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 添加/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑轮播图' : '添加轮播图'"
      width="600px"
      @close="resetForm"
    >
      <el-form
        ref="bannerFormRef"
        :model="bannerForm"
        :rules="bannerRules"
        label-width="80px"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="bannerForm.title" placeholder="请输入标题" />
        </el-form-item>

        <el-form-item label="图片" prop="image">
          <el-input v-model="bannerForm.image" placeholder="请输入图片URL" />
          <div class="image-preview" v-if="bannerForm.image">
            <el-image
              :src="bannerForm.image"
              fit="cover"
              style="width: 200px; height: 100px; margin-top: 10px; border-radius: 4px;"
            />
          </div>
        </el-form-item>

        <el-form-item label="链接" prop="link_url">
          <el-input v-model="bannerForm.link_url" placeholder="请输入跳转链接（可选）" />
        </el-form-item>

        <el-form-item label="排序" prop="sort_order">
          <el-input-number
            v-model="bannerForm.sort_order"
            :min="0"
            :max="999"
            controls-position="right"
          />
        </el-form-item>

        <el-form-item label="状态">
          <el-switch v-model="bannerForm.is_active" />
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
import adminApi from '@/api/admin'

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const banners = ref([])
const bannerFormRef = ref()

// 搜索表单
const searchForm = reactive({
  title: '',
  status: ''
})

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 轮播图表单
const bannerForm = reactive({
  id: null,
  title: '',
  image: '',
  link_url: '',
  sort_order: 0,
  is_active: true
})

// 表单验证规则
const bannerRules = {
  title: [
    { required: true, message: '请输入标题', trigger: 'blur' },
    { min: 2, max: 100, message: '标题长度在2到100个字符', trigger: 'blur' }
  ],
  image: [
    { required: true, message: '请输入图片URL', trigger: 'blur' },
    { type: 'url', message: '请输入有效的URL', trigger: 'blur' }
  ],
  sort_order: [
    { required: true, message: '请输入排序值', trigger: 'blur' }
  ]
}

// 获取轮播图列表
const getBanners = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      ...searchForm
    }
    
    const response = await adminApi.getBannerList(params)
    banners.value = (response.results || response.data || response).map(item => ({
      ...item,
      statusLoading: false
    }))
    
    if (response.count !== undefined) {
      pagination.total = response.count
    }
  } catch (error) {
    console.error('获取轮播图列表失败:', error)
    ElMessage.error('获取轮播图列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  getBanners()
}

// 重置搜索
const resetSearch = () => {
  Object.assign(searchForm, {
    title: '',
    status: ''
  })
  pagination.page = 1
  getBanners()
}

// 分页处理
const handleSizeChange = (size) => {
  pagination.pageSize = size
  pagination.page = 1
  getBanners()
}

const handleCurrentChange = (page) => {
  pagination.page = page
  getBanners()
}

// 显示添加对话框
const showAddDialog = () => {
  isEdit.value = false
  dialogVisible.value = true
}

// 编辑轮播图
const editBanner = (banner) => {
  isEdit.value = true
  Object.assign(bannerForm, banner)
  dialogVisible.value = true
}

// 切换状态
const toggleStatus = async (banner) => {
  banner.statusLoading = true
  try {
    await adminApi.toggleBannerStatus(banner.id, banner.is_active)
    ElMessage.success('状态更新成功')
  } catch (error) {
    console.error('状态更新失败:', error)
    ElMessage.error('状态更新失败')
    // 恢复原状态
    banner.is_active = !banner.is_active
  } finally {
    banner.statusLoading = false
  }
}

// 删除轮播图
const deleteBanner = async (banner) => {
  try {
    await ElMessageBox.confirm(`确定要删除轮播图"${banner.title}"吗？`, '删除轮播图', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await adminApi.deleteBanner(banner.id)
    ElMessage.success('轮播图删除成功')
    getBanners()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除轮播图失败:', error)
      ElMessage.error('删除轮播图失败')
    }
  }
}

// 提交表单
const handleSubmit = async () => {
  if (!bannerFormRef.value) return

  try {
    await bannerFormRef.value.validate()
    submitting.value = true

    if (isEdit.value) {
      await adminApi.updateBanner(bannerForm.id, bannerForm)
      ElMessage.success('轮播图更新成功')
    } else {
      await adminApi.createBanner(bannerForm)
      ElMessage.success('轮播图添加成功')
    }

    dialogVisible.value = false
    resetForm()
    getBanners()
  } catch (error) {
    if (error.errors) {
      // 表单验证错误
      return
    }
    console.error('操作失败:', error)
    ElMessage.error(isEdit.value ? '轮播图更新失败' : '轮播图添加失败')
  } finally {
    submitting.value = false
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(bannerForm, {
    id: null,
    title: '',
    image: '',
    link_url: '',
    sort_order: 0,
    is_active: true
  })
  
  if (bannerFormRef.value) {
    bannerFormRef.value.resetFields()
  }
}

// 格式化日期
const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}

// 组件挂载时获取数据
onMounted(() => {
  getBanners()
})
</script>

<style scoped>
.banner-management {
  padding: 20px;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h1 {
  font-size: 24px;
  color: #303133;
  margin: 0 0 8px 0;
}

.page-header p {
  color: #606266;
  margin: 0;
}

.search-card {
  margin-bottom: 20px;
}

.search-form {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.table-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.image-preview {
  margin-top: 10px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .banner-management {
    padding: 10px;
  }
  
  .search-form {
    flex-direction: column;
    align-items: stretch;
  }
  
  .card-header {
    flex-direction: column;
    gap: 10px;
    align-items: stretch;
  }
}
</style>
