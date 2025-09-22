<template>
  <el-menu
    :default-active="activeMenu"
    router
    class="sidebar-menu"
    background-color="#1d1e1f"
    text-color="#fff"
    active-text-color="#409EFF"
  >
    <!-- 首页 -->
    <el-menu-item index="/recruiter/home">
      <el-icon><HomeFilled /></el-icon>
      <span>招聘首页</span>
    </el-menu-item>

    <!-- 招聘AI助手 -->
    <el-menu-item index="/recruiter/ai-chat">
      <el-icon><ChatDotRound /></el-icon>
      <span>招聘助手</span>
    </el-menu-item>

    <!-- 个人中心 -->
    <el-menu-item index="/recruiter/profile">
      <el-icon><User /></el-icon>
      <span>个人中心</span>
    </el-menu-item>
  </el-menu>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  HomeFilled,
  Briefcase,
  UserFilled,
  User,
  List,
  Plus,
  Search,
  Star,
  ChatDotRound,
  ChatLineRound,
  DocumentChecked
} from '@element-plus/icons-vue'

const route = useRoute()

// 当前激活的菜单
const activeMenu = computed(() => {
  return route.path
})
</script>

<style lang="scss" scoped>
.sidebar-menu {
  height: 100%;
  border-right: none;
  
  :deep(.el-menu-item) {
    &:hover {
      background-color: #2d2e30;
    }
    
    &.is-active {
      background-color: #2d2e30;
    }
  }
}

:deep(.el-sub-menu) {
  .el-sub-menu__title {
    &:hover {
      background-color: #2d2e30 !important;
    }
  }
  
  .el-menu {
    background-color: #1d1e1f !important;
  }
}
</style> 