<template>
  <div class="category-management">
    <div class="page-header">
      <h1>商品分类管理</h1>
      <p>管理系统所有商品分类信息</p>
    </div>

    <!-- 搜索和操作栏 -->
    <el-card class="search-card">
      <div class="search-form">
        <el-form :model="searchForm" inline>
          <el-form-item label="分类名称">
            <el-input 
              v-model="searchForm.name" 
              placeholder="请输入分类名称"
              clearable
              style="width: 200px"
            />
          </el-form-item>
          <el-form-item label="分类状态">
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

    <!-- 分类列表 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>分类列表</span>
          <el-button type="primary" @click="handleAdd">
            <el-icon><Plus /></el-icon>
            添加分类
          </el-button>
        </div>
      </template>

      <el-table 
        :data="filteredCategoryList" 
        style="width: 100%" 
        v-loading="loading"
        :header-cell-style="{ background: '#f5f7fa', color: '#606266' }"
        row-key="id"
        :tree-props="{children: 'children', hasChildren: 'hasChildren'}"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="分类名称" min-width="200">
          <template #default="{ row }">
            <span :style="{ paddingLeft: row.level * 20 + 'px' }">
              {{ row.name }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="parent_name" label="父分类" width="150">
          <template #default="{ row }">
            {{ row.parent ? row.parent.name : '顶级分类' }}
          </template>
        </el-table-column>
        <el-table-column prop="sort_order" label="排序" width="100" />
        <el-table-column prop="is_active" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)">
              编辑
            </el-button>
            <el-button 
              v-if="!row.parent"
              type="info" 
              size="small" 
              @click="handleAddChild(row)"
            >
              添加子分类
            </el-button>
            <el-popconfirm
              title="确定要删除这个分类吗？"
              @confirm="handleDelete(row.id)"
            >
              <template #reference>
                <el-button type="danger" size="small">
                  删除
                </el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :small="false"
          :disabled="false"
          :background="true"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 添加/编辑分类对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      @close="resetForm"
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="父分类" prop="parent">
          <el-select 
            v-model="form.parent" 
            placeholder="请选择父分类（不选择则为顶级分类）"
            clearable
            style="width: 100%"
          >
            <el-option 
              v-for="category in parentCategoryOptions" 
              :key="category.id" 
              :label="category.name" 
              :value="category.id" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="分类图片" prop="image">
          <el-input v-model="form.image" placeholder="请输入分类图片URL（可选）" />
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number 
            v-model="form.sort_order" 
            :min="0" 
            :max="9999"
            placeholder="数值越小越靠前"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-switch 
            v-model="form.is_active" 
            active-text="启用" 
            inactive-text="禁用" 
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">
            确定
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import adminApi from '@/api/admin'
import { formatDate } from '@/utils/date'

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const categoryList = ref([])
const formRef = ref()

// 搜索表单
const searchForm = reactive({
  name: '',
  status: ''
})

// 表单数据
const form = reactive({
  id: null,
  name: '',
  parent: null,
  image: '',
  sort_order: 0,
  is_active: true
})

// 表单验证规则
const rules = {
  name: [
    { required: true, message: '请输入分类名称', trigger: 'blur' },
    { min: 1, max: 50, message: '分类名称长度在 1 到 50 个字符', trigger: 'blur' }
  ],
  sort_order: [
    { required: true, message: '请输入排序值', trigger: 'blur' },
    { type: 'number', message: '排序值必须为数字', trigger: 'blur' }
  ]
}

// 计算属性
const dialogTitle = computed(() => {
  return form.id ? '编辑分类' : '添加分类'
})

const filteredCategoryList = computed(() => {
  let list = [...categoryList.value]
  
  if (searchForm.name) {
    list = list.filter(item => 
      item.name.toLowerCase().includes(searchForm.name.toLowerCase())
    )
  }
  
  if (searchForm.status) {
    const isActive = searchForm.status === 'active'
    list = list.filter(item => item.is_active === isActive)
  }
  
  return list
})

const parentCategoryOptions = computed(() => {
  // 只显示顶级分类作为父分类选项，避免循环引用
  return categoryList.value.filter(item => !item.parent && item.id !== form.id)
})

// 方法
const getCategoryList = async () => {
  try {
    loading.value = true
    const response = await adminApi.getCategoryList()
    
    // 构建树形结构
    const categories = response.data || []
    const categoryMap = {}
    const rootCategories = []
    
    // 创建映射
    categories.forEach(category => {
      categoryMap[category.id] = { ...category, children: [] }
    })
    
    // 构建树形结构
    categories.forEach(category => {
      if (category.parent) {
        const parent = categoryMap[category.parent]
        if (parent) {
          parent.children.push(categoryMap[category.id])
        }
      } else {
        rootCategories.push(categoryMap[category.id])
      }
    })
    
    categoryList.value = rootCategories
    total.value = categories.length
  } catch (error) {
    console.error('获取分类列表失败:', error)
    ElMessage.error('获取分类列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  getCategoryList()
}

const resetSearch = () => {
  searchForm.name = ''
  searchForm.status = ''
  handleSearch()
}

const handleAdd = () => {
  resetForm()
  dialogVisible.value = true
}

const handleAddChild = (parentCategory) => {
  resetForm()
  form.parent = parentCategory.id
  dialogVisible.value = true
}

const handleEdit = (row) => {
  form.id = row.id
  form.name = row.name
  form.parent = row.parent?.id || null
  form.image = row.image || ''
  form.sort_order = row.sort_order || 0
  form.is_active = row.is_active
  dialogVisible.value = true
}

const handleDelete = async (id) => {
  try {
    await adminApi.deleteCategory(id)
    ElMessage.success('删除成功')
    getCategoryList()
  } catch (error) {
    console.error('删除分类失败:', error)
    ElMessage.error('删除失败')
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  try {
    await formRef.value.validate()
    submitting.value = true
    
    const submitData = {
      name: form.name,
      parent: form.parent || null,
      image: form.image || null,
      sort_order: form.sort_order,
      is_active: form.is_active
    }
    
    if (form.id) {
      await adminApi.updateCategory(form.id, submitData)
      ElMessage.success('更新成功')
    } else {
      await adminApi.createCategory(submitData)
      ElMessage.success('创建成功')
    }
    
    dialogVisible.value = false
    getCategoryList()
  } catch (error) {
    if (error.name !== 'ElFormValidateError') {
      console.error('提交失败:', error)
      ElMessage.error('操作失败')
    }
  } finally {
    submitting.value = false
  }
}

const resetForm = () => {
  form.id = null
  form.name = ''
  form.parent = null
  form.image = ''
  form.sort_order = 0
  form.is_active = true
  
  if (formRef.value) {
    formRef.value.clearValidate()
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  currentPage.value = 1
  getCategoryList()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  getCategoryList()
}

// 生命周期
onMounted(() => {
  getCategoryList()
})
</script>

<style lang="scss" scoped>
.category-management {
  padding: 20px;

  .page-header {
    margin-bottom: 20px;
    
    h1 {
      color: #303133;
      font-size: 28px;
      font-weight: 500;
      margin: 0 0 8px 0;
    }
    
    p {
      color: #606266;
      font-size: 14px;
      margin: 0;
    }
  }

  .search-card {
    margin-bottom: 20px;

    .search-form {
      .el-form {
        margin: 0;
      }
    }
  }

  .table-card {
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      span {
        font-size: 16px;
        font-weight: 500;
        color: #303133;
      }
    }

    .pagination-wrapper {
      display: flex;
      justify-content: center;
      margin-top: 20px;
    }
  }

  :deep(.el-table) {
    .el-table__row {
      &:hover {
        background-color: #f5f7fa;
      }
    }
  }

  .dialog-footer {
    .el-button {
      margin-left: 10px;
    }
  }
}
</style>
