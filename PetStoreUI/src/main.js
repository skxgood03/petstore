import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import 'element-plus/dist/index.css'
import 'normalize.css'
import './styles/index.scss'
import { useUserStore } from './stores/user'

import App from './App.vue'
import router from './router'

// 创建应用实例
const app = createApp(App)
const pinia = createPinia()
app.use(pinia)

// 注册 Element Plus 图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 使用插件
app.use(router)
app.use(ElementPlus, {
  size: 'default'
})

// 错误处理
app.config.errorHandler = (err, vm, info) => {
  console.error('Vue Error:', err, info)
}

// 异步初始化并挂载应用
async function initApp() {
  try {
    // 初始化用户状态
    const userStore = useUserStore()
    await userStore.init()
  } catch (error) {
    console.error('初始化用户状态失败:', error)
  } finally {
    // 无论初始化是否成功，都挂载应用
    app.mount('#app')
  }
}

// 启动应用
initApp()
