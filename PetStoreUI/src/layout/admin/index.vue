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
          <el-icon class="fold-btn" @click="isCollapse = !isCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <breadcrumb />
        </div>
        <div class="header-right">
          <el-dropdown>
            <span class="user-info">
              {{ username }}
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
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
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Fold, Expand } from '@element-plus/icons-vue'
import Sidebar from './sidebar.vue'

const router = useRouter()
const userStore = useUserStore()
const isCollapse = ref(false)

const username = computed(() => userStore.userInfo?.username || '管理员')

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
    background-color: #304156;
    color: #fff;
    transition: width 0.3s;
  }
  
  .el-header {
    background-color: #fff;
    border-bottom: 1px solid #dcdfe6;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 20px;
    
    .header-left {
      display: flex;
      align-items: center;
      gap: 20px;
      
      .fold-btn {
        cursor: pointer;
        font-size: 20px;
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