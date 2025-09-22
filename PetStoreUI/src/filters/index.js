import dayjs from 'dayjs'

// 时间格式化
export function formatTime(value, format = 'YYYY-MM-DD HH:mm:ss') {
  if (!value) return ''
  return dayjs(value).format(format)
}

// 金额格式化
export function formatMoney(value, currency = '¥') {
  if (!value) return `${currency}0.00`
  return `${currency}${Number(value).toFixed(2)}`
}

// 文件大小格式化
export function formatFileSize(value) {
  if (!value) return '0 B'
  
  const units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']
  let size = value
  let unitIndex = 0
  
  while (size >= 1024 && unitIndex < units.length - 1) {
    size /= 1024
    unitIndex++
  }
  
  return `${size.toFixed(2)} ${units[unitIndex]}`
}

// 手机号脱敏
export function maskPhone(value) {
  if (!value) return ''
  return value.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}

// 注册全局过滤器
export function setupFilters(app) {
  app.config.globalProperties.$filters = {
    formatTime,
    formatMoney,
    formatFileSize,
    maskPhone
  }
} 