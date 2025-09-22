/**
 * Parse the time to string
 * @param {(Object|string|number)} time
 * @param {string} cFormat
 * @returns {string}
 */
export function parseTime(time, cFormat) {
  if (arguments.length === 0) {
    return null
  }
  const format = cFormat || '{y}-{m}-{d} {h}:{i}:{s}'
  let date
  if (typeof time === 'object') {
    date = time
  } else {
    if ((typeof time === 'string') && (/^[0-9]+$/.test(time))) {
      time = parseInt(time)
    }
    if ((typeof time === 'number') && (time.toString().length === 10)) {
      time = time * 1000
    }
    date = new Date(time)
  }
  const formatObj = {
    y: date.getFullYear(),
    m: date.getMonth() + 1,
    d: date.getDate(),
    h: date.getHours(),
    i: date.getMinutes(),
    s: date.getSeconds(),
    a: date.getDay()
  }
  const time_str = format.replace(/{(y|m|d|h|i|s|a)+}/g, (result, key) => {
    let value = formatObj[key]
    // Note: getDay() returns 0 on Sunday
    if (key === 'a') { return ['日', '一', '二', '三', '四', '五', '六'][value ] }
    if (result.length > 0 && value < 10) {
      value = '0' + value
    }
    return value || 0
  })
  return time_str
}

/**
 * 获取简历状态对应的标签类型
 * @param {string} status - 简历状态
 * @returns {string} 对应的标签类型
 */
export function getStatusTagType(status) {
  if (!status) return 'info'
  
  const statusMap = {
    'ACTIVE': 'success',
    'INACTIVE': 'info',
    'DELETED': 'danger',
    'PENDING': 'warning',
    'REJECTED': 'danger',
    'APPROVED': 'success',
    'PROCESSING': 'warning',
    'COMPLETED': 'success',
    'FAILED': 'danger'
  }
  
  return statusMap[status] || 'info'
}

/**
 * 获取简历状态对应的文本
 * @param {string} status - 简历状态
 * @returns {string} 对应的状态文本
 */
export function getResumeStatusText(status) {
  if (!status) return '未知状态'
  
  const statusMap = {
    'ACTIVE': '有效',
    'INACTIVE': '无效',
    'DELETED': '已删除',
    'PENDING': '待审核',
    'REJECTED': '已拒绝',
    'APPROVED': '已通过',
    'PROCESSING': '处理中'
  }
  
  return statusMap[status] || status
}

/**
 * 获取向量状态对应的文本
 * @param {string} status - 向量状态
 * @returns {string} 对应的状态文本
 */
export function getVectorStatusText(status) {
  if (!status) return '未知状态'
  
  const statusMap = {
    'PENDING': '待处理',
    'PROCESSING': '处理中',
    'COMPLETED': '已完成',
    'FAILED': '处理失败'
  }
  
  return statusMap[status] || status
}

/**
 * 防抖函数
 * @param {Function} func - 要执行的函数
 * @param {number} wait - 延迟执行的毫秒数
 * @param {boolean} immediate - 是否立即执行
 * @returns {Function} 防抖函数
 */
export function debounce(func, wait, immediate) {
  let timeout, args, context, timestamp, result

  const later = function() {
    const last = Date.now() - timestamp
    if (last < wait && last > 0) {
      timeout = setTimeout(later, wait - last)
    } else {
      timeout = null
      if (!immediate) {
        result = func.apply(context, args)
        if (!timeout) context = args = null
      }
    }
  }

  return function(...args) {
    context = this
    timestamp = Date.now()
    const callNow = immediate && !timeout
    if (!timeout) timeout = setTimeout(later, wait)
    if (callNow) {
      result = func.apply(context, args)
      context = args = null
    }
    return result
  }
}

/**
 * 生成唯一ID
 * @returns {string} 唯一ID
 */
export function generateUUID() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0
    const v = c === 'x' ? r : (r & 0x3 | 0x8)
    return v.toString(16)
  })
}

/**
 * 深拷贝对象
 * @param {Object} obj - 要拷贝的对象
 * @returns {Object} 拷贝后的对象
 */
export function deepClone(obj) {
  if (obj === null || typeof obj !== 'object') {
    return obj
  }
  
  const clone = Array.isArray(obj) ? [] : {}
  
  Object.keys(obj).forEach(key => {
    clone[key] = deepClone(obj[key])
  })
  
  return clone
}

/**
 * 格式化文件大小
 * @param {number} bytes - 文件大小（字节）
 * @returns {string} 格式化后的文件大小
 */
export function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB', 'PB', 'EB', 'ZB', 'YB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

export default {
  parseTime,
  getStatusTagType,
  getResumeStatusText,
  getVectorStatusText,
  debounce,
  generateUUID,
  deepClone,
  formatFileSize
} 