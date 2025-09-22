<template>
  <div class="sidebar-container">
    <el-menu
      :default-active="activeMenu"
      class="el-menu-vertical"
      background-color="#304156"
      text-color="#bfcbd9"
      active-text-color="#409EFF"
      router
      unique-opened
    >
      <el-menu-item index="/admin/dashboard">
        <el-icon><icon-menu /></el-icon>
        <span>仪表盘</span>
      </el-menu-item>
      
      <!-- 用户管理 -->
      <el-sub-menu index="/admin/user">
        <template #title>
          <el-icon><user /></el-icon>
          <span>用户管理</span>
        </template>
        <el-menu-item index="/admin/user/list">
          <el-icon><list /></el-icon>
          <span>用户列表</span>
        </el-menu-item>
      </el-sub-menu>
      
      <!-- 向量管理 -->
      <el-sub-menu index="/admin/vector">
        <template #title>
          <el-icon><connection /></el-icon>
          <span>向量管理</span>
        </template>
        <el-menu-item index="/admin/vector/status">
          <el-icon><monitor /></el-icon>
          <span>服务状态</span>
        </el-menu-item>
        <el-menu-item index="/admin/vector/test">
          <el-icon><search /></el-icon>
          <span>相似度测试</span>
        </el-menu-item>
      </el-sub-menu>
      
      <!-- 聊天管理菜单已删除 -->
      
      <!-- 个人中心 -->
      <el-menu-item index="/admin/profile">
        <el-icon><user /></el-icon>
        <span>个人中心</span>
      </el-menu-item>
    </el-menu>
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'
import { computed } from 'vue'
import {
  User,
  List,
  Plus,
  Connection,
  Monitor,
  Search,
  DataAnalysis,
  Menu as IconMenu
} from '@element-plus/icons-vue'

const route = useRoute()

const activeMenu = computed(() => {
  return route.path
})
</script>

<style scoped>
.sidebar-container {
  height: 100%;
  background-color: #304156;
}

.el-menu-vertical {
  border-right: none;
}

.el-menu-item, .el-sub-menu__title {
  height: 56px;
  line-height: 56px;
}

.el-menu-item i, .el-sub-menu__title i {
  margin-right: 10px;
  width: 24px;
  text-align: center;
  font-size: 18px;
  vertical-align: middle;
}
</style> 