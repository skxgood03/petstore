/**
 * 日期格式化工具函数
 */

/**
 * 格式化日期时间
 * @param {string|Date} datetime - 日期时间
 * @param {string} format - 格式化模板，默认为 'YYYY-MM-DD HH:mm:ss'
 * @returns {string} 格式化后的日期字符串
 */
export function formatDate(datetime, format = 'YYYY-MM-DD HH:mm:ss') {
  if (!datetime) return ''
  
  const date = new Date(datetime)
  if (isNaN(date.getTime())) return ''
  
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')
  
  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

/**
 * 格式化日期（不包含时间）
 * @param {string|Date} datetime - 日期时间
 * @returns {string} 格式化后的日期字符串
 */
export function formatDateOnly(datetime) {
  return formatDate(datetime, 'YYYY-MM-DD')
}

/**
 * 格式化时间（不包含日期）
 * @param {string|Date} datetime - 日期时间
 * @returns {string} 格式化后的时间字符串
 */
export function formatTimeOnly(datetime) {
  return formatDate(datetime, 'HH:mm:ss')
}

/**
 * 格式化为相对时间
 * @param {string|Date} datetime - 日期时间
 * @returns {string} 相对时间字符串
 */
export function formatRelativeTime(datetime) {
  if (!datetime) return ''
  
  const date = new Date(datetime)
  if (isNaN(date.getTime())) return ''
  
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  
  const minute = 60 * 1000
  const hour = minute * 60
  const day = hour * 24
  const month = day * 30
  const year = month * 12
  
  if (diff < minute) {
    return '刚刚'
  } else if (diff < hour) {
    return Math.floor(diff / minute) + '分钟前'
  } else if (diff < day) {
    return Math.floor(diff / hour) + '小时前'
  } else if (diff < month) {
    return Math.floor(diff / day) + '天前'
  } else if (diff < year) {
    return Math.floor(diff / month) + '个月前'
  } else {
    return Math.floor(diff / year) + '年前'
  }
}

/**
 * 中文日期格式化
 * @param {string|Date} datetime - 日期时间
 * @returns {string} 中文格式的日期字符串
 */
export function formatDateChinese(datetime) {
  if (!datetime) return ''
  
  const date = new Date(datetime)
  if (isNaN(date.getTime())) return ''
  
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

export default {
  formatDate,
  formatDateOnly,
  formatTimeOnly,
  formatRelativeTime,
  formatDateChinese
}
