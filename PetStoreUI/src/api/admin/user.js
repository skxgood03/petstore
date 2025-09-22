import request from '@/utils/request'

// 管理员端 - 用户管理API
export default {
  /**
   * 分页获取用户列表
   * @param {Object} params - 查询参数
   * @returns {Promise<Object>} 用户列表和分页信息
   */
  getUserList(params) {
    return request({
      url: '/admin/user/list',
      method: 'get',
      params
    })
  },

  /**
   * 获取用户详情
   * @param {number} id - 用户ID
   * @returns {Promise<Object>} 用户详情
   */
  getUserDetail(id) {
    return request({
      url: `/admin/user/${id}`,
      method: 'get'
    })
  },

  /**
   * 创建新用户
   * @param {Object} data - 用户信息
   * @returns {Promise<Object>} 创建的用户对象
   */
  createUser(data) {
    return request({
      url: '/admin/user',
      method: 'post',
      data
    })
  },

  /**
   * 更新用户信息
   * @param {number} id - 用户ID
   * @param {Object} data - 更新的用户信息
   * @returns {Promise<Object>} 更新后的用户对象
   */
  updateUser(id, data) {
    return request({
      url: `/admin/user/${id}`,
      method: 'put',
      data
    })
  },

  /**
   * 删除用户
   * @param {number} id - 用户ID
   * @returns {Promise<boolean>} 是否删除成功
   */
  deleteUser(id) {
    return request({
      url: `/admin/user/${id}`,
      method: 'delete'
    })
  },

  /**
   * 启用/禁用用户
   * @param {number} id - 用户ID
   * @param {number} status - 状态(0=禁用,1=启用)
   * @returns {Promise<boolean>} 是否更新成功
   */
  updateUserStatus(id, status) {
    return request({
      url: `/admin/user/${id}/status/${status}`,
      method: 'put'
    })
  },

  /**
   * 批量更新用户状态
   * @param {number} status - 状态(0=禁用,1=启用)
   * @param {Array<number>} userIds - 用户ID数组
   * @returns {Promise<boolean>} 是否更新成功
   */
  batchUpdateUserStatus(status, userIds) {
    return request({
      url: `/admin/user/batch-status/${status}`,
      method: 'put',
      data: userIds
    })
  },

  /**
   * 重置用户密码
   * @param {number} id - 用户ID
   * @param {string} newPassword - 新密码
   * @returns {Promise<boolean>} 是否重置成功
   */
  resetUserPassword(id, newPassword) {
    return request({
      url: `/admin/user/${id}/reset-password`,
      method: 'post',
      data: {
        newPassword
      }
    })
  },

  /**
   * 获取用户角色列表（用于下拉选择）
   * @returns {Array<Object>} 角色选项
   */
  getUserRoleOptions() {
    return [
      { label: '求职者', value: 1 },
      { label: '招聘者', value: 2 },
      { label: '管理员', value: 3 }
    ]
  },

  /**
   * 获取用户状态选项（用于下拉选择）
   * @returns {Array<Object>} 状态选项
   */
  getUserStatusOptions() {
    return [
      { label: '禁用', value: 0 },
      { label: '启用', value: 1 }
    ]
  }
} 