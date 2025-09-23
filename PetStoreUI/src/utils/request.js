import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'
import { useUserStore } from '@/stores/user'

const service = axios.create({
  baseURL: 'http://8.133.192.180:8085',
  timeout: 60000,
  withCredentials: true
})

// 不需要认证的白名单路径
const whiteList = [
  '/api/auth/login/',
  '/api/auth/register/',
  '/api/categories/',
  '/api/products/',
  '/api/banners/',
  '/api/reviews/'
]

// 请求拦截器
service.interceptors.request.use(
  config => {
    // 添加Token认证
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Token ${token}`
    }
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  response => {
    console.log('响应拦截器 - 原始响应:', response)
    const res = response.data
    console.log('响应拦截器 - 返回数据:', res)
    return res
  },
  error => {
    console.error('响应错误:', error)
    
    if (error.response) {
      const { status, data } = error.response
      
      switch (status) {
        case 401:
          const userStore = useUserStore()
          userStore.logout()
          break
        case 403:
          ElMessage.error('无权限访问')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 500:
          ElMessage.error('服务器内部错误')
          break
        default:
          ElMessage.error(data?.message || error.message || '请求失败')
      }
    } else {
      ElMessage.error('网络错误，请检查网络连接')
    }
    
    return Promise.reject(error)
  }
)

// 导入状态码常量
const ResultCode = {
  SUCCESS: 200,
  ERROR: 500,
  UNAUTHORIZED: 401,
  FORBIDDEN: 403,
  PARAM_ERROR: 400,
  NOT_FOUND: 404
}

export default service