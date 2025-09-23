import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import AdminLayout from '@/components/Layout/AdminLayout.vue'

// 路由配置
const routes = [
  // 首页 - 重定向到用户首页
  {
    path: '/',
    name: 'Home',
    redirect: '/user/home',
    meta: { title: '宠物商店' }
  },
  
  // 用户首页
  {
    path: '/user/home',
    name: 'UserHome',
    component: () => import('@/views/user/Home.vue'),
    meta: { title: '宠物商店' }
  },
  
  // 用户认证
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/user/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/user/Register.vue'),
    meta: { title: '注册', requiresAuth: false }
  },
  
  // 商品相关
  {
    path: '/products',
    name: 'ProductList',
    component: () => import('@/views/user/ProductList.vue'),
    meta: { title: '商品列表' }
  },
  {
    path: '/product/:id',
    name: 'ProductDetail',
    component: () => import('@/views/user/ProductDetail.vue'),
    meta: { title: '商品详情' }
  },
  
  // 购物车
  {
    path: '/cart',
    name: 'Cart',
    component: () => import('@/views/user/Cart.vue'),
    meta: { title: '购物车', requiresAuth: true }
  },
  
  // 订单相关
  {
    path: '/checkout',
    name: 'Checkout',
    component: () => import('@/views/user/Checkout.vue'),
    meta: { title: '结算订单', requiresAuth: true }
  },
  {
    path: '/orders',
    name: 'OrderList',
    component: () => import('@/views/user/OrderList.vue'),
    meta: { title: '我的订单', requiresAuth: true }
  },
  {
    path: '/order/:id',
    name: 'OrderDetail',
    component: () => import('@/views/user/OrderDetail.vue'),
    meta: { title: '订单详情', requiresAuth: true }
  },
  
  // 用户中心
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/user/Profile.vue'),
    meta: { title: '个人信息', requiresAuth: true }
  },
  {
    path: '/addresses',
    name: 'AddressList',
    component: () => import('@/views/user/AddressList.vue'),
    meta: { title: '收货地址', requiresAuth: true }
  },
  {
    path: '/change-password',
    name: 'ChangePassword',
    component: () => import('@/views/user/ChangePassword.vue'),
    meta: { title: '修改密码', requiresAuth: true }
  },
  
  // 搜索页面
  {
    path: '/search',
    name: 'SearchResults',
    component: () => import('@/views/user/SearchResults.vue'),
    meta: { title: '搜索结果' }
  },
  
  // 浏览历史
  {
    path: '/browse-history',
    name: 'BrowseHistory',
    component: () => import('@/views/user/BrowseHistory.vue'),
    meta: { title: '浏览历史', requiresAuth: true }
  },
  
  // 支付相关
  {
    path: '/payment/:id',
    name: 'Payment',
    component: () => import('@/views/user/Payment.vue'),
    meta: { title: '订单支付', requiresAuth: true }
  },
  {
    path: '/payment/result',
    name: 'PaymentResult',
    component: () => import('@/views/user/PaymentResult.vue'),
    meta: { title: '支付结果', requiresAuth: true }
  },
  
  // 商品评价
  {
    path: '/review/:orderId',
    name: 'ProductReview',
    component: () => import('@/views/user/ProductReview.vue'),
    meta: { title: '商品评价', requiresAuth: true }
  },
  
  // 测试页面
  {
    path: '/api-test',
    name: 'ApiTest',
    component: () => import('@/views/user/ApiTest.vue'),
    meta: { title: 'API测试' }
  },
  
  // 管理端
  {
    path: '/admin',
    component: AdminLayout,
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: '',
        redirect: '/admin/dashboard'
      },
      {
        path: 'dashboard',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/Dashboard.vue'),
        meta: { title: '管理后台 - 数据统计' }
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('@/views/admin/UserManagement.vue'),
        meta: { title: '管理后台 - 用户管理' }
      },
      {
        path: 'orders',
        name: 'AdminOrders',
        component: () => import('@/views/admin/OrderManagement.vue'),
        meta: { title: '管理后台 - 订单管理' }
      },
      {
        path: 'products',
        name: 'AdminProducts',
        component: () => import('@/views/admin/ProductManagement.vue'),
        meta: { title: '管理后台 - 商品管理' }
      },
      {
        path: 'categories',
        name: 'AdminCategories',
        component: () => import('@/views/admin/CategoryManagement.vue'),
        meta: { title: '管理后台 - 商品分类' }
      },
      {
        path: 'banners',
        name: 'AdminBanners',
        component: () => import('@/views/admin/BannerManagement.vue'),
        meta: { title: '管理后台 - 轮播图管理' }
      },
      {
        path: 'vaccine-certificates',
        name: 'AdminVaccineCertificates',
        component: () => import('@/views/admin/VaccineCertificateManagement.vue'),
        meta: { title: '管理后台 - 疫苗证明管理' }
      }
    ]
  },

  // 错误页面
  {
    path: '/404',
    name: '404',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '页面不存在' }
  },
  {
    path: '/403',
    name: '403',
    component: () => import('@/views/error/403.vue'),
    meta: { title: '访问被拒绝' }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/404'
  }
]

// 创建路由实例
const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const userStore = useUserStore()
  
  // 设置页面标题
  if (to.meta.title) {
    document.title = to.meta.title
  }
  
  // 检查是否需要认证
  if (to.meta.requiresAuth) {
    if (!userStore.isLoggedIn) {
      next({
        path: '/login',
        query: { redirect: to.fullPath }
      })
      return
    }
  }
  
  // 检查是否需要管理员权限
  if (to.meta.requiresAdmin) {
    if (!userStore.isLoggedIn) {
      next({
        path: '/login',
        query: { redirect: to.fullPath }
      })
      return
    }
    
    // 检查管理员权限 - 只允许超级管理员访问
    const userInfo = userStore.userInfo
    if (!userInfo || !userInfo.is_superuser) {
      next({
        path: '/403',
        query: { message: '您没有权限访问管理后台' }
      })
      return
    }
  }
  
  // 如果已登录用户访问登录或注册页面，根据角色重定向
  if ((to.path === '/login' || to.path === '/register') && userStore.isLoggedIn) {
    const userInfo = userStore.userInfo
    // 只有超级管理员才重定向到管理后台
    if (userInfo && userInfo.is_superuser) {
      next('/admin/dashboard')
    } else {
      next('/user/home')
    }
    return
  }
  
  next()
})

export default router
