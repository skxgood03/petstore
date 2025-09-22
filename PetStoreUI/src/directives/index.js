import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

// 权限指令
const permission = {
  mounted(el, binding) {
    const { value } = binding
    const userStore = useUserStore()
    
    if (value && userStore.hasRole && !userStore.hasRole(value)) {
      el.parentNode?.removeChild(el)
    }
  }
}

// 防抖指令
const debounce = {
  mounted(el, binding) {
    const { value } = binding
    if (typeof value !== 'function') return
    
    let timer = null
    el.handler = () => {
      if (timer) {
        clearTimeout(timer)
      }
      timer = setTimeout(() => {
        value()
      }, 500)
    }
    el.addEventListener('click', el.handler)
  },
  unmounted(el) {
    el.removeEventListener('click', el.handler)
  }
}

// 长按指令
const longpress = {
  mounted(el, binding) {
    const { value } = binding
    if (typeof value !== 'function') return
    
    let pressTimer = null
    const start = (e) => {
      if (e.button) return
      if (pressTimer === null) {
        pressTimer = setTimeout(() => {
          value(e)
        }, 800)
      }
    }
    const cancel = () => {
      if (pressTimer !== null) {
        clearTimeout(pressTimer)
        pressTimer = null
      }
    }
    
    el.addEventListener('mousedown', start)
    el.addEventListener('touchstart', start)
    el.addEventListener('mouseout', cancel)
    el.addEventListener('touchend', cancel)
    el.addEventListener('click', cancel)
  }
}

// 复制指令
const copy = {
  mounted(el, binding) {
    el.copyData = binding.value
    el.addEventListener('click', () => {
      const textarea = document.createElement('textarea')
      textarea.value = el.copyData.toString()
      document.body.appendChild(textarea)
      textarea.select()
      document.execCommand('Copy')
      document.body.removeChild(textarea)
      ElMessage.success('复制成功')
    })
  }
}

// 注册所有指令
export function setupDirectives(app) {
  app.directive('permission', permission)
  app.directive('debounce', debounce)
  app.directive('longpress', longpress)
  app.directive('copy', copy)
} 