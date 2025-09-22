<template>
  <div class="profile-page">
    <!-- 顶部导航栏 -->
    <AppHeader />
    
    <div class="container">
      <div class="page-header">
        <h1>个人信息</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item>个人信息</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="profile-container" v-loading="loading">
        <div class="profile-content">
          <div class="avatar-section">
            <div class="avatar-wrapper">
              <el-avatar :size="100" :src="avatarUrl" :icon="UserFilled" />
              <el-upload
                ref="avatarUploadRef"
                :show-file-list="false"
                :before-upload="beforeAvatarUpload"
                :auto-upload="false"
                accept="image/*"
                @change="handleAvatarChange"
              >
                <el-button type="primary" size="small" class="upload-btn" :loading="avatarUploading">
                  {{ avatarUploading ? '上传中...' : '更换头像' }}
                </el-button>
              </el-upload>
            </div>
          </div>

          <div class="form-section">
            <el-form
              ref="profileFormRef"
              :model="profileForm"
              :rules="profileRules"
              label-width="100px"
              label-position="left"
            >
              <el-form-item label="用户名" prop="username">
                <el-input
                  v-model="profileForm.username"
                  placeholder="请输入用户名"
                  disabled
                />
              </el-form-item>

              <el-form-item label="邮箱" prop="email">
                <el-input
                  v-model="profileForm.email"
                  placeholder="请输入邮箱"
                />
              </el-form-item>

              <el-form-item label="手机号" prop="phone">
                <el-input
                  v-model="profileForm.phone"
                  placeholder="请输入手机号"
                />
              </el-form-item>

              <el-form-item label="性别" prop="gender">
                <el-radio-group v-model="profileForm.gender">
                  <el-radio label="male">男</el-radio>
                  <el-radio label="female">女</el-radio>
                  <el-radio label="other">其他</el-radio>
                </el-radio-group>
              </el-form-item>

              <el-form-item label="生日" prop="birth_date">
                <el-date-picker
                  v-model="profileForm.birth_date"
                  type="date"
                  placeholder="请选择生日"
                  format="YYYY-MM-DD"
                  value-format="YYYY-MM-DD"
                />
              </el-form-item>

              <el-form-item>
                <el-button
                  type="primary"
                  @click="handleSubmit"
                  :loading="submitting"
                >
                  保存修改
                </el-button>
                <el-button @click="resetForm">重置</el-button>
              </el-form-item>
            </el-form>
          </div>
        </div>

        <!-- 账户安全 -->
        <div class="security-section">
          <h2>账户安全</h2>
          <div class="security-items">
            <div class="security-item">
              <div class="item-info">
                <div class="item-title">登录密码</div>
                <div class="item-desc">定期更换密码，保护账户安全</div>
              </div>
              <el-button type="primary" @click="changePassword">修改密码</el-button>
            </div>
            
            <div class="security-item">
              <div class="item-info">
                <div class="item-title">手机绑定</div>
                <div class="item-desc">
                  {{ userInfo.phone ? `已绑定手机: ${maskPhone(userInfo.phone)}` : '未绑定手机' }}
                </div>
              </div>
              <el-button type="primary">
                {{ userInfo.phone ? '更换手机' : '绑定手机' }}
              </el-button>
            </div>
            
            <div class="security-item">
              <div class="item-info">
                <div class="item-title">邮箱绑定</div>
                <div class="item-desc">
                  {{ userInfo.email ? `已绑定邮箱: ${maskEmail(userInfo.email)}` : '未绑定邮箱' }}
                </div>
              </div>
              <el-button type="primary">
                {{ userInfo.email ? '更换邮箱' : '绑定邮箱' }}
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { UserFilled } from '@element-plus/icons-vue'
import AppHeader from '@/components/Layout/AppHeader.vue'
import authApi from '@/api/auth'
import fileApi from '@/api/common/file'

const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const loading = ref(false)
const submitting = ref(false)
const avatarUploading = ref(false)
const profileFormRef = ref()
const avatarUploadRef = ref()

// 用户信息 - 只包含后端返回的字段
const userInfo = ref({
  id: '',
  username: '',
  email: '',
  phone: '',
  gender: '',
  birth_date: null,
  avatar: '',
  date_joined: ''
})

// 头像相关
const avatarUrl = computed(() => {
  if (!userInfo.value.avatar) return ''
  
  // 后端现在返回完整URL，直接使用
  return userInfo.value.avatar
})

// 表单数据 - 只包含后端支持的字段
const profileForm = reactive({
  username: '',
  email: '',
  phone: '',
  gender: '',
  birth_date: null
})

// 表单验证规则
const profileRules = {
  email: [
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号格式', trigger: 'blur' }
  ]
}

// 获取用户信息
const getUserInfo = async () => {
  loading.value = true
  try {
    const response = await authApi.getProfile()
    const userData = response.data || response
    
    userInfo.value = userData
    Object.assign(profileForm, userData)
    
    // 更新用户store中的信息
    userStore.setUserInfo(userData)
  } catch (error) {
    console.error('获取用户信息失败:', error)
    ElMessage.error('获取用户信息失败，请重新登录')
    // 如果获取用户信息失败，可能是token过期，跳转到登录页
    router.push('/login')
  } finally {
    loading.value = false
  }
}

// 提交表单
const handleSubmit = async () => {
  if (!profileFormRef.value) return

  try {
    await profileFormRef.value.validate()
    submitting.value = true

    // 只发送后端支持的字段
    const updateData = {
      email: profileForm.email,
      phone: profileForm.phone,
      gender: profileForm.gender,
      birth_date: profileForm.birth_date
    }

    console.log('准备发送的数据:', updateData)

    const response = await authApi.updateProfile(updateData)
    
    console.log('更新个人信息响应:', response)
    
    if (response && response.message === '更新成功') {
      const updatedUser = response.user || response
      
      console.log('更新后的用户信息:', updatedUser)
      
      // 更新本地用户信息
      Object.assign(userInfo.value, updatedUser)
      Object.assign(profileForm, {
        username: updatedUser.username,
        email: updatedUser.email,
        phone: updatedUser.phone,
        gender: updatedUser.gender,
        birth_date: updatedUser.birth_date
      })
      
      // 更新用户store中的信息
      userStore.setUserInfo(updatedUser)
      
      ElMessage.success('个人信息更新成功')
    } else {
      console.error('更新失败，响应:', response)
      ElMessage.error(response.message || '更新失败')
    }
  } catch (error) {
    console.error('更新用户信息失败:', error)
    console.error('错误详情:', error.response?.data)
    ElMessage.error(error.response?.data?.message || error.message || '更新用户信息失败')
  } finally {
    submitting.value = false
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(profileForm, {
    username: userInfo.value.username,
    email: userInfo.value.email,
    phone: userInfo.value.phone,
    gender: userInfo.value.gender,
    birth_date: userInfo.value.birth_date
  })
}

// 修改密码
const changePassword = () => {
  router.push('/change-password')
}

// 手机号掩码
const maskPhone = (phone) => {
  if (!phone) return ''
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}

// 邮箱掩码
const maskEmail = (email) => {
  if (!email) return ''
  const [username, domain] = email.split('@')
  if (username.length <= 2) return email
  const maskedUsername = username.substring(0, 2) + '*'.repeat(username.length - 2)
  return `${maskedUsername}@${domain}`
}

// 头像上传前的验证
const beforeAvatarUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('上传头像图片大小不能超过 2MB!')
    return false
  }

  avatarUploading.value = true
  return true
}

// 头像文件选择改变
const handleAvatarChange = (file) => {
  if (!file.raw) return
  
  // 将文件转换为Base64或直接使用FormData上传
  uploadAvatar(file.raw)
}

// 上传头像
const uploadAvatar = async (file) => {
  avatarUploading.value = true
  
  try {
    const formData = new FormData()
    formData.append('avatar', file)
    
    // 使用用户信息更新接口来上传头像
    const response = await authApi.updateProfile(formData)
    
    // 检查响应结构 - 根据后端实际返回的数据结构调整
    if (response && response.message === '更新成功') {
      const updatedUser = response.user || response
      
      // 更新本地用户信息
      Object.assign(userInfo.value, updatedUser)
      Object.assign(profileForm, {
        username: updatedUser.username,
        email: updatedUser.email,
        phone: updatedUser.phone,
        gender: updatedUser.gender,
        birth_date: updatedUser.birth_date
      })
      
      // 更新用户store中的信息
      userStore.setUserInfo(updatedUser)
      
      ElMessage.success('头像上传成功')
    } else {
      ElMessage.error(response.message || '头像上传失败')
    }
  } catch (error) {
    console.error('头像上传失败:', error)
    ElMessage.error(error.response?.data?.message || '头像上传失败，请重试')
  } finally {
    avatarUploading.value = false
  }
}

// 组件挂载时获取数据
onMounted(() => {
  getUserInfo()
})
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.profile-page .container {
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

.profile-container {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.profile-content {
  background: white;
  border-radius: 8px;
  padding: 30px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.avatar-section {
  display: flex;
  justify-content: center;
  margin-bottom: 30px;
  padding-bottom: 30px;
  border-bottom: 1px solid #eee;
}

.avatar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.upload-btn {
  font-size: 12px;
}

.form-section {
  max-width: 500px;
  margin: 0 auto;
}

.security-section {
  background: white;
  border-radius: 8px;
  padding: 30px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.security-section h2 {
  margin: 0 0 20px;
  font-size: 18px;
  color: #2c3e50;
}

.security-items {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.security-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border: 1px solid #eee;
  border-radius: 8px;
}

.item-info {
  flex: 1;
}

.item-title {
  font-size: 16px;
  font-weight: 500;
  color: #2c3e50;
  margin-bottom: 5px;
}

.item-desc {
  font-size: 14px;
  color: #7f8c8d;
}

@media (max-width: 768px) {
  .security-item {
    flex-direction: column;
    gap: 15px;
    text-align: center;
  }
  
  .form-section {
    max-width: 100%;
  }
}
</style>
