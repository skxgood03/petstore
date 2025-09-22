<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-form">
        <div class="logo">
          <h1>🐾 宠物商店</h1>
          <p>欢迎回来</p>
        </div>

        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          @submit.prevent="handleLogin"
        >
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              size="large"
              prefix-icon="User"
            />
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              prefix-icon="Lock"
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              :loading="loading"
              @click="handleLogin"
              class="login-btn"
            >
              登录
            </el-button>
          </el-form-item>
        </el-form>

        <div class="login-footer">
          <p>还没有账号？<router-link to="/register">立即注册</router-link></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore, USER_ROLE_TYPE } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const loginFormRef = ref()
const loading = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return

  try {
    await loginFormRef.value.validate()
    loading.value = true

    const redirectPath = await userStore.login(loginForm)
    if (redirectPath) {
      // 登录成功，使用返回的重定向路径
      const redirect = route.query.redirect
      if (redirect) {
        router.push(redirect)
      } else {
        router.push(redirectPath)
      }
    }
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    loading.value = false
  }
}

// 检查用户是否已登录
onMounted(async () => {
  const message = route.query.message
  if (message) {
    ElMessage.warning(message)
  }
  
  // 检查用户是否已登录
  if (userStore.isLoggedIn) {
    // 如果已登录，根据角色类型跳转到对应首页
    const roleType = userStore.userInfo?.roleType
    let path = '/'
    
    switch (roleType) {
      case USER_ROLE_TYPE.ADMIN:
        path = '/admin/dashboard'
        break
      case USER_ROLE_TYPE.USER:
        path = '/user/home'
        break
      default:
        path = '/'
    }
    
    console.log('用户已登录，重定向到:', path)
    router.replace(path)
  } else {
    // 如果没有登录状态，检查是否有token
    const token = localStorage.getItem('token')
    if (token) {
      // 如果有token，尝试获取用户信息
      try {
        await userStore.init()
        if (userStore.isLoggedIn) {
          const roleType = userStore.userInfo?.roleType
          let path = '/'
          
          switch (roleType) {
            case USER_ROLE_TYPE.ADMIN:
              path = '/admin/dashboard'
              break
            case USER_ROLE_TYPE.USER:
              path = '/user/home'
              break
            default:
              path = '/'
          }
          
          console.log('获取用户信息成功，重定向到:', path)
          router.replace(path)
        }
      } catch (error) {
        console.error('获取用户信息失败:', error)
        // 获取用户信息失败，清除token
        localStorage.removeItem('token')
      }
    }
  }
})
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.login-container {
  background: white;
  border-radius: 12px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  width: 100%;
  max-width: 400px;
}

.login-form {
  padding: 40px;
}

.logo {
  text-align: center;
  margin-bottom: 40px;
}

.logo h1 {
  margin: 0 0 10px;
  font-size: 28px;
  color: #2c3e50;
}

.logo p {
  margin: 0;
  color: #7f8c8d;
  font-size: 16px;
}

.login-btn {
  width: 100%;
  height: 48px;
  font-size: 16px;
}

.login-footer {
  text-align: center;
  margin-top: 20px;
}

.login-footer p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.login-footer a {
  color: #409eff;
  text-decoration: none;
}

.login-footer a:hover {
  text-decoration: underline;
}

:deep(.el-input__wrapper) {
  padding: 12px 16px;
}

:deep(.el-form-item) {
  margin-bottom: 24px;
}
</style>
