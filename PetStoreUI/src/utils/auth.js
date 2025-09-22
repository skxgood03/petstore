// Token 在 localStorage 中的 key
const TOKEN_KEY = 'token'

/**
 * 获取 token
 */
export const getToken = () => {
  return localStorage.getItem(TOKEN_KEY)
}

/**
 * 设置 token
 * @param {string} token
 */
export const setToken = (token) => {
  return localStorage.setItem(TOKEN_KEY, token)
}

/**
 * 移除 token
 */
export const removeToken = () => {
  return localStorage.removeItem(TOKEN_KEY)
}

/**
 * 检查是否有 token
 */
export const hasToken = () => {
  return !!getToken()
} 