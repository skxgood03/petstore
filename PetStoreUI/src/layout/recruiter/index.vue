<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside width="200px">
      <Sidebar />
    </el-aside>
    
    <el-container>
      <!-- 顶部导航 -->
      <el-header height="60px">
        <div class="header-left">
          <h2 class="system-title">招聘者中心</h2>
        </div>
        <div class="header-right">
          <el-dropdown>
            <span class="user-info">
              {{ username }}
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="router.push('/recruiter/profile')">个人中心</el-dropdown-item>
                <el-dropdown-item divided @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <!-- 主内容区 -->
      <el-main>
        <router-view></router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessageBox, ElMessage } from 'element-plus'
import Sidebar from './sidebar.vue'
import { computed } from 'vue'
import { ArrowDown, SwitchButton } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const username = computed(() => userStore.userInfo?.username || '招聘者')

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      type: 'warning',
      confirmButtonText: '确定',
      cancelButtonText: '取消'
    })
    
    await userStore.logout()
    ElMessage.success('退出成功')
    
    // 强制刷新页面并跳转到登录页
    window.location.replace('/login')
  } catch (error) {
    if (error !== 'cancel' && error?.message !== 'Navigation cancelled') {
      console.error('退出失败:', error)
      ElMessage.error('退出失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.layout-container {
  height: 100vh;
  
  .el-aside {
    background-color: #1d1e1f;
    color: #fff;
  }
  
  .el-header {
    background-color: #fff;
    border-bottom: 1px solid #dcdfe6;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 20px;
    
    .header-left {
      .system-title {
        margin: 0;
        color: #409EFF;
        font-size: 18px;
      }
    }
    
    .header-right {
      .user-info {
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 8px;
      }
    }
  }
  
  .el-main {
    background-color: #f0f2f5;
    padding: 0;
  }
}
</style> 