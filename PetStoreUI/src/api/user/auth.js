import request from '@/utils/request'

// 认证相关接口
export default {
  /**
   * 用户登录
   * @param {Object} data 登录信息
   * @param {string} data.username 用户名
   * @param {string} data.password 密码
   */
  login(data) {
    return request({
      url: '/auth/login',
      method: 'post',
      data
    })
  },

  /**
   * 用户注册
   * @param {Object} data 注册信息
   * @param {string} data.username 用户名
   * @param {string} data.passwordHash 密码（将被后端加密）
   * @param {string} data.email 邮箱
   * @param {string} data.phone 手机号
   */
  register(data) {
    // 确保前端使用的字段名与后端匹配
    // 如果前端使用password字段，需要在此处转换为passwordHash
    const registerData = { ...data }
    if (registerData.password && !registerData.passwordHash) {
      registerData.passwordHash = registerData.password
      delete registerData.password
    }

    // 确保日志记录用于调试
    if (process.env.NODE_ENV === 'development') {
      console.log('注册数据:', registerData)
    }

    return request({
      url: '/auth/register',
      method: 'post',
      data: registerData
    })
  },

  /**
   * 退出登录 - 只清除前端状态
   */
  logout() {
    return Promise.resolve()
  },

  /**
   * 获取当前用户信息
   */
  getUserInfo() {
    return request({
      url: '/auth/user',
      method: 'get'
    })
  },

  /**
   * 更新用户信息
   * @param {Object} data - 用户信息
   * @returns {Promise}
   */
  updateUserInfo(data) {
    return request({
      url: '/user/profile',
      method: 'put',
      data
    })
  },

  /**
   * 修改密码
   * @param {string} oldPassword - 原密码
   * @param {string} newPassword - 新密码
   * @returns {Promise}
   */
  updatePassword(oldPassword, newPassword) {
    return request({
      url: '/user/profile/password',
      method: 'put',
      data: {  // 修改为data而不是params，因为后端使用@RequestBody
        oldPassword,
        newPassword
      }
    })
  },

  /**
   * 更新头像
   */
  updateUserAvatar(file) {
    const formData = new FormData()
    formData.append('file', file)
    return request({
      url: '/user/profile/avatar',
      method: 'post',
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 申请成为裁判
   * @param {Object} data - 申请数据
   * @param {string} data.applicationData - 申请资料
   * @returns {Promise}
   */
  applyForReferee(data) {
    return request({
      url: '/user/profile/referee-application',
      method: 'post',
      data
    })
  },

  /**
   * 获取裁判申请状态
   * @returns {Promise<Object>} 申请状态信息
   * @returns {number} response.data.applicationStatus - 申请状态(0=未申请,1=审核中,2=审核通过,3=审核拒绝)
   * @returns {string} response.data.applicationData - 申请资料
   * @returns {boolean} response.data.isReferee - 是否为裁判
   */
  getRefereeApplicationStatus() {
    return request({
      url: '/user/profile/referee-application',
      method: 'get'
    })
  }
} 