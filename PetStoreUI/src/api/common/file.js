import request from '@/utils/request'

/**
 * 文件上传相关接口
 */
const fileApi = {
  /**
   * 通用文件上传
   * @param {File} file - 要上传的文件
   * @returns {Promise} 返回上传结果，包含文件URL
   */
  uploadFile(file) {
    const formData = new FormData()
    formData.append('file', file)
    return request({
      url: '/comm/files/upload',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 上传头像
   * @param {File} file - 要上传的头像文件
   * @returns {Promise} 返回上传结果，包含头像URL
   */
  uploadAvatar(file) {
    const formData = new FormData()
    formData.append('file', file)
    return request({
      url: '/comm/files/avatar',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 获取文件预览URL
   * @param {string} type - 文件类型：'profile'|'avatar'|'temp'
   * @param {string} filename - 文件名
   * @returns {string} 文件预览URL
   */
  getPreviewUrl(type, filename) {
    // 根据后端controller的实现，type应该是以下之一: profile, avatar, temp
    if (!['profile', 'avatar', 'temp'].includes(type)) {
      console.warn(`文件类型 ${type} 不在有效范围内，使用默认类型 'profile'`)
      type = 'profile'
    }
    
    // 确保文件名存在
    if (!filename) {
      console.error('文件名不能为空')
      return ''
    }
    
    return `/comm/files/preview/${type}/${filename}`
  },

  /**
   * 从完整路径中提取文件名
   * @param {string} path - 文件路径
   * @returns {string} 文件名
   */
  getFilenameFromPath(path) {
    if (!path) return ''
    
    // 移除URL参数
    const pathWithoutParams = path.split('?')[0]
    
    // 处理不同格式的路径
    // 例如: /uploads/avatars/abc.jpg 或 /comm/files/preview/avatar/abc.jpg
    const segments = pathWithoutParams.split('/')
    return segments[segments.length - 1]
  },

  /**
   * 从路径推断文件类型
   * @param {string} path - 文件路径
   * @returns {string} 文件类型 ('profile'|'avatar'|'temp')
   */
  getTypeFromPath(path) {
    if (!path) return 'profile'
    
    if (path.includes('/avatars/') || path.includes('/avatar/')) {
      return 'avatar'
    } else if (path.includes('/temp/')) {
      return 'temp'
    }
    
    return 'profile'
  },

  /**
   * 获取完整的文件URL
   * @param {string} path - 文件路径
   * @returns {string} 完整的文件URL
   */
  getFullUrl(path) {
    if (!path) return ''
    
    // 如果已经是完整URL，直接返回
    if (path.startsWith('http')) return path
    
    // 如果是预览URL格式，直接组合
    if (path.startsWith('/comm/files/preview/')) {
      const baseUrl = request.defaults.baseURL
      return `${baseUrl}${path}`
    }
    
    // 处理上传后返回的相对路径，例如 /uploads/avatars/xxx.jpg
    if (path.startsWith('/uploads/')) {
      // 提取文件类型和文件名
      const type = this.getTypeFromPath(path)
      const filename = this.getFilenameFromPath(path)
      
      // 构建预览URL
      const previewUrl = this.getPreviewUrl(type, filename)
      const baseUrl = request.defaults.baseURL
      
      const fullUrl = `${baseUrl}${previewUrl}`
      console.log('构建文件URL:', {
        path,
        type,
        filename,
        previewUrl,
        fullUrl
      })
      
      return fullUrl
    }
    
    // 对于其他情况，使用默认组合
    const baseUrl = request.defaults.baseURL
    return `${baseUrl}${path}`
  }
}

export default fileApi 