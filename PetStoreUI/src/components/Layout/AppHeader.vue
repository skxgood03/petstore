<template>
  <header class="app-header">
    <div class="header-container">
      <!-- 品牌logo -->
      <div class="brand" @click="$router.push('/')">
        <div class="brand-logo">
          <i class="el-icon-shop"></i>
        </div>
        <span class="brand-text">萌宠商城</span>
      </div>

      <!-- 搜索框 -->
      <div class="search-box">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索您需要的商品..."
          size="default"
          class="search-input"
          @keyup.enter="handleSearch"
        >
          <template #append>
            <el-button @click="handleSearch">
              <i class="el-icon-search"></i>
            </el-button>
          </template>
        </el-input>
      </div>

      <!-- 用户信息和导航 -->
      <div class="user-section">
        <!-- 购物车 -->
        <div class="cart-icon" @click="$router.push('/cart')">
          <el-badge :value="cartStore.cartCount" class="cart-badge" v-if="cartStore.cartCount > 0">
            <el-icon class="cart-icon-svg">
              <ShoppingCart />
            </el-icon>
          </el-badge>
          <el-icon v-else class="cart-icon-svg">
            <ShoppingCart />
          </el-icon>
        </div>

        <!-- 用户头像下拉菜单 -->
        <el-dropdown class="user-dropdown" @command="handleCommand">
          <div class="user-avatar">
            <el-avatar :size="35" :src="userAvatar">
              <i class="el-icon-user-solid"></i>
            </el-avatar>
            <span class="username">{{ username }}</span>
            <i class="el-icon-arrow-down"></i>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">
                <i class="el-icon-user"></i>
                个人中心
              </el-dropdown-item>
              <el-dropdown-item command="orders">
                <i class="el-icon-document"></i>
                我的订单
              </el-dropdown-item>
              <el-dropdown-item command="cart">
                <i class="el-icon-shopping-cart-2"></i>
                购物车
              </el-dropdown-item>
              <el-dropdown-item command="addresses">
                <i class="el-icon-location"></i>
                收货地址
              </el-dropdown-item>
              <el-dropdown-item command="history">
                <i class="el-icon-view"></i>
                浏览历史
              </el-dropdown-item>
              <el-dropdown-item divided command="logout">
                <i class="el-icon-switch-button"></i>
                退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'
import { ShoppingCart } from '@element-plus/icons-vue'
import fileApi from '@/api/common/file'

const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const searchKeyword = ref('')

// 计算属性
const username = computed(() => userStore.userInfo?.username || '用户')
const userAvatar = computed(() => {
  const avatar = userStore.userInfo?.avatar
  if (!avatar) return ''
  
  // 后端现在返回完整URL，直接使用
  return avatar
})

// 搜索处理
const handleSearch = () => {
  if (searchKeyword.value.trim()) {
    router.push({
      path: '/search',
      query: { q: searchKeyword.value.trim() }
    })
  }
}

// 处理用户下拉菜单命令
const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'orders':
      router.push('/orders')
      break
    case 'cart':
      router.push('/cart')
      break
    case 'addresses':
      router.push('/addresses')
      break
    case 'history':
      router.push('/browse-history')
      break
    case 'logout':
      handleLogout()
      break
  }
}

// 退出登录
const handleLogout = async () => {
  try {
    await userStore.logout()
    router.push('/login')
  } catch (error) {
    console.error('退出登录失败:', error)
  }
}

// 监听用户登录状态变化，获取购物车数量
watch(() => userStore.isLoggedIn, async (isLoggedIn) => {
  if (isLoggedIn) {
    try {
      await cartStore.getCartList()
    } catch (error) {
      console.error('获取购物车数据失败:', error)
    }
  }
}, { immediate: true })

onMounted(async () => {
  // 如果用户已登录，获取购物车数据
  if (userStore.isLoggedIn) {
    try {
      await cartStore.getCartList()
    } catch (error) {
      console.error('获取购物车数据失败:', error)
    }
  }
})
</script>

<style scoped>
.app-header {
  background: #ffffff;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
}

/* 品牌logo */
.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
  cursor: pointer;
  transition: opacity 0.3s;
}

.brand:hover {
  opacity: 0.8;
}

.brand-logo {
  width: 40px;
  height: 40px;
  background: #409eff;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.3rem;
  color: white;
}

.brand-text {
  font-size: 1.3rem;
  font-weight: 600;
  color: #303133;
}

/* 搜索框 */
.search-box {
  flex: 1;
  max-width: 400px;
}

.search-input :deep(.el-input__wrapper) {
  border-radius: 4px;
}

/* 用户区域 */
.user-section {
  display: flex;
  align-items: center;
  gap: 20px;
  flex-shrink: 0;
}

.cart-icon {
  position: relative;
  padding: 8px;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.cart-icon:hover {
  background-color: #f5f7fa;
  transform: translateY(-1px);
}

.cart-icon-svg {
  font-size: 22px;
  color: #409eff;
  transition: color 0.3s ease;
}

.cart-icon:hover .cart-icon-svg {
  color: #337ecc;
}

.cart-badge {
  line-height: 1;
}

/* 用户头像下拉菜单 */
.user-dropdown {
  cursor: pointer;
}

.user-avatar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-avatar:hover {
  background-color: #f5f7fa;
}

.username {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.user-avatar i {
  font-size: 12px;
  color: #909399;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-container {
    flex-wrap: wrap;
    height: auto;
    padding: 10px 20px;
  }
  
  .search-box {
    order: 3;
    flex-basis: 100%;
    margin-top: 10px;
    max-width: none;
  }
  
  .user-section {
    gap: 15px;
  }
  
  .username {
    display: none;
  }
}

@media (max-width: 480px) {
  .brand-text {
    display: none;
  }
  
  .cart-icon {
    padding: 6px;
  }
  
  .user-avatar {
    padding: 6px 8px;
  }
}
</style>
