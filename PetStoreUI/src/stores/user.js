import { defineStore } from 'pinia'
import { ref } from 'vue'
import authApi from '@/api/auth'
import { ElMessage } from 'element-plus'
import router from '@/router'

// 用户角色类型常量
export const USER_ROLE_TYPE = {
  ADMIN: 'admin',
  USER: 'user'
}

export const useUserStore = defineStore('user', () => {
  const userInfo = ref(null)
  const isLoggedIn = ref(false)

  // 获取用户角色
  const getUserRole = (user) => {
    // 只有超级管理员才被认为是管理员
    if (user && user.is_superuser) {
      return USER_ROLE_TYPE.ADMIN
    }
    return USER_ROLE_TYPE.USER
  }

  // 根据角色获取重定向路径
  const getRedirectPath = (role) => {
    switch (role) {
      case USER_ROLE_TYPE.ADMIN:
        return '/admin/dashboard'
      case USER_ROLE_TYPE.USER:
      default:
        return '/user/home'
    }
  }

  // 登录
  const login = async (credentials) => {
    try {
      const response = await authApi.login(credentials)
      if (response.message === '登录成功' && response.token) {
        const user = response.user
        const role = getUserRole(user)
        
        // 添加角色信息到用户对象
        const userWithRole = { ...user, roleType: role }
        
        userInfo.value = userWithRole
        isLoggedIn.value = true
        
        // 保存Token和用户信息到localStorage
        localStorage.setItem('token', response.token)
        localStorage.setItem('userInfo', JSON.stringify(userWithRole))
        
        ElMessage.success('登录成功')
        
        // 返回重定向路径
        return getRedirectPath(role)
      }
    } catch (error) {
      ElMessage.error(error.message || '登录失败')
      return false
    }
  }

  // 注册
  const register = async (userData) => {
    try {
      const response = await authApi.register(userData)
      if (response.message === '注册成功') {
        ElMessage.success('注册成功，请登录')
        return true
      }
    } catch (error) {
      ElMessage.error(error.message || '注册失败')
      return false
    }
  }

  // 退出登录
  const logout = async () => {
    try {
      await authApi.logout()
    } catch (error) {
      console.error('退出登录API调用失败:', error)
    } finally {
      // 无论API调用是否成功，都清除本地状态
      userInfo.value = null
      isLoggedIn.value = false
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      ElMessage.success('退出成功')
      router.push('/login')
    }
  }

  // 获取用户信息
  const getUserInfo = async () => {
    try {
      const response = await authApi.getProfile()
      
      // 添加角色信息
      const role = getUserRole(response)
      const userWithRole = { ...response, roleType: role }
      
      userInfo.value = userWithRole
      isLoggedIn.value = true
      
      // 更新localStorage中的用户信息
      localStorage.setItem('userInfo', JSON.stringify(userWithRole))
      
      return userWithRole
    } catch (error) {
      userInfo.value = null
      isLoggedIn.value = false
      throw error
    }
  }

  // 更新用户信息
  const updateUserInfo = async (data) => {
    try {
      const response = await authApi.updateProfile(data)
      if (response.message === '更新成功') {
        userInfo.value = response.user
        ElMessage.success('更新成功')
        return true
      }
    } catch (error) {
      ElMessage.error(error.message || '更新失败')
      return false
    }
  }

  // 修改密码
  const changePassword = async (passwordData) => {
    try {
      const response = await authApi.changePassword(passwordData)
      if (response.message === '密码修改成功') {
        ElMessage.success('密码修改成功')
        return true
      }
    } catch (error) {
      ElMessage.error(error.message || '密码修改失败')
      return false
    }
  }

  // 设置用户信息
  const setUserInfo = (newUserInfo) => {
    userInfo.value = newUserInfo
    if (newUserInfo) {
      isLoggedIn.value = true
      localStorage.setItem('userInfo', JSON.stringify(newUserInfo))
    }
  }

  // 初始化用户状态
  const init = async () => {
    try {
      // 从localStorage获取token和用户信息
      const token = localStorage.getItem('token')
      const savedUserInfo = localStorage.getItem('userInfo')
      
      console.log('初始化用户状态 - Token:', token ? '存在' : '不存在')
      console.log('初始化用户状态 - UserInfo:', savedUserInfo ? '存在' : '不存在')
      
      if (token && savedUserInfo) {
        const parsedUserInfo = JSON.parse(savedUserInfo)
        
        // 如果用户信息没有roleType，则根据is_staff/is_superuser添加
        if (!parsedUserInfo.roleType) {
          parsedUserInfo.roleType = getUserRole(parsedUserInfo)
          localStorage.setItem('userInfo', JSON.stringify(parsedUserInfo))
        }
        
        userInfo.value = parsedUserInfo
        isLoggedIn.value = true
        
        console.log('设置用户登录状态为true, 角色:', parsedUserInfo.roleType)
        
        // 验证token是否有效
        try {
          const currentUser = await getUserInfo()
          console.log('Token验证成功，用户信息:', currentUser)
          
          // 更新角色信息
          const role = getUserRole(currentUser)
          const userWithRole = { ...currentUser, roleType: role }
          userInfo.value = userWithRole
          localStorage.setItem('userInfo', JSON.stringify(userWithRole))
        } catch (error) {
          console.log('Token验证失败，清除本地存储')
          // token无效，清除本地存储
          localStorage.removeItem('token')
          localStorage.removeItem('userInfo')
          userInfo.value = null
          isLoggedIn.value = false
        }
      } else {
        console.log('没有Token或用户信息，保持未登录状态')
      }
    } catch (error) {
      console.error('初始化用户状态失败:', error)
    }
  }

  return {
    userInfo,
    isLoggedIn,
    login,
    register,
    logout,
    getUserInfo,
    updateUserInfo,
    changePassword,
    setUserInfo,
    init
  }
})
