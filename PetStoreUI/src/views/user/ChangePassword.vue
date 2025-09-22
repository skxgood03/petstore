<template>
  <div class="change-password-page">
    <div class="container">
      <div class="page-header">
        <h1>修改密码</h1>
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/profile' }">个人信息</el-breadcrumb-item>
          <el-breadcrumb-item>修改密码</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="password-container">
        <div class="password-form">
          <div class="form-header">
            <el-icon class="header-icon"><Lock /></el-icon>
            <h2>修改登录密码</h2>
            <p>为了您的账户安全，请定期更换密码</p>
          </div>

          <el-form
            ref="passwordFormRef"
            :model="passwordForm"
            :rules="passwordRules"
            label-width="120px"
            @submit.prevent="handleSubmit"
          >
            <el-form-item label="当前密码" prop="currentPassword">
              <el-input
                v-model="passwordForm.currentPassword"
                type="password"
                placeholder="请输入当前密码"
                show-password
                size="large"
              />
            </el-form-item>

            <el-form-item label="新密码" prop="newPassword">
              <el-input
                v-model="passwordForm.newPassword"
                type="password"
                placeholder="请输入新密码"
                show-password
                size="large"
              />
              <div class="password-tips">
                <p>密码要求：</p>
                <ul>
                  <li :class="{ valid: hasMinLength }">至少6个字符</li>
                  <li :class="{ valid: hasNumber }">包含数字</li>
                  <li :class="{ valid: hasLetter }">包含字母</li>
                </ul>
              </div>
            </el-form-item>

            <el-form-item label="确认新密码" prop="confirmPassword">
              <el-input
                v-model="passwordForm.confirmPassword"
                type="password"
                placeholder="请再次输入新密码"
                show-password
                size="large"
                @keyup.enter="handleSubmit"
              />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                size="large"
                :loading="submitting"
                @click="handleSubmit"
                class="submit-btn"
              >
                修改密码
              </el-button>
              <el-button size="large" @click="handleCancel">
                取消
              </el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 安全提示 -->
        <div class="security-tips">
          <h3>安全提示</h3>
          <ul>
            <li>请使用复杂密码，包含字母、数字和特殊字符</li>
            <li>不要使用与其他网站相同的密码</li>
            <li>定期更换密码，建议每3个月更换一次</li>
            <li>不要在公共场所输入密码</li>
            <li>如发现账户异常，请立即修改密码并联系客服</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { Lock } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const submitting = ref(false)
const passwordFormRef = ref()

// 表单数据
const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 密码强度检查
const hasMinLength = computed(() => passwordForm.newPassword.length >= 6)
const hasNumber = computed(() => /\d/.test(passwordForm.newPassword))
const hasLetter = computed(() => /[a-zA-Z]/.test(passwordForm.newPassword))

// 验证确认密码
const validateConfirmPassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请确认新密码'))
  } else if (value !== passwordForm.newPassword) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

// 验证新密码
const validateNewPassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请输入新密码'))
  } else if (value.length < 6) {
    callback(new Error('密码长度不能少于6位'))
  } else if (value === passwordForm.currentPassword) {
    callback(new Error('新密码不能与当前密码相同'))
  } else {
    callback()
  }
}

// 表单验证规则
const passwordRules = {
  currentPassword: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  newPassword: [
    { validator: validateNewPassword, trigger: 'blur' }
  ],
  confirmPassword: [
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

// 提交表单
const handleSubmit = async () => {
  if (!passwordFormRef.value) return

  try {
    await passwordFormRef.value.validate()
    submitting.value = true

    const passwordData = {
      current_password: passwordForm.currentPassword,
      new_password: passwordForm.newPassword
    }

    const success = await userStore.changePassword(passwordData)
    if (success) {
      // 清空表单
      passwordForm.currentPassword = ''
      passwordForm.newPassword = ''
      passwordForm.confirmPassword = ''
      
      // 跳转回个人信息页面
      setTimeout(() => {
        router.push('/profile')
      }, 1500)
    }
  } catch (error) {
    console.error('修改密码失败:', error)
  } finally {
    submitting.value = false
  }
}

// 取消操作
const handleCancel = () => {
  router.back()
}
</script>

<style scoped>
.change-password-page {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding: 20px 0;
}

.container {
  max-width: 600px;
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

.password-container {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.password-form {
  background: white;
  border-radius: 8px;
  padding: 40px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.form-header {
  text-align: center;
  margin-bottom: 40px;
}

.header-icon {
  font-size: 48px;
  color: #409eff;
  margin-bottom: 15px;
}

.form-header h2 {
  margin: 0 0 10px;
  font-size: 24px;
  color: #2c3e50;
}

.form-header p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.password-tips {
  margin-top: 10px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 4px;
  font-size: 12px;
}

.password-tips p {
  margin: 0 0 8px;
  color: #2c3e50;
  font-weight: 500;
}

.password-tips ul {
  margin: 0;
  padding-left: 20px;
  list-style: none;
}

.password-tips li {
  margin-bottom: 5px;
  color: #e74c3c;
  position: relative;
}

.password-tips li::before {
  content: '✗';
  position: absolute;
  left: -15px;
  color: #e74c3c;
}

.password-tips li.valid {
  color: #27ae60;
}

.password-tips li.valid::before {
  content: '✓';
  color: #27ae60;
}

.submit-btn {
  width: 120px;
  margin-right: 15px;
}

.security-tips {
  background: white;
  border-radius: 8px;
  padding: 30px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.security-tips h3 {
  margin: 0 0 20px;
  font-size: 18px;
  color: #2c3e50;
}

.security-tips ul {
  margin: 0;
  padding-left: 20px;
  color: #7f8c8d;
  line-height: 1.6;
}

.security-tips li {
  margin-bottom: 8px;
}

@media (max-width: 768px) {
  .password-form {
    padding: 30px 20px;
  }
  
  .security-tips {
    padding: 20px;
  }
  
  .submit-btn {
    width: 100%;
    margin-right: 0;
    margin-bottom: 10px;
  }
}
</style>
