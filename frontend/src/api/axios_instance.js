import axios from 'axios'
import { ElLoading, ElMessage } from 'element-plus'
import router from '@/router'

const instance = axios.create({
  baseURL: '/api',
})

let loadingInstance = null

instance.interceptors.request.use(
  (config) => {
    // 统一注入 JWT，避免各页面手动加头遗漏（已显式设置时不覆盖）
    const token = localStorage.getItem('access_token')
    if (token && !config.headers?.Authorization) {
      config.headers = config.headers || {}
      config.headers.Authorization = `Bearer ${token}`
    }
    if (config.showLoading !== false && !loadingInstance) {
      loadingInstance = ElLoading.service({
        text: '正在加载...',
        background: 'rgba(0, 0, 0, 0.7)',
      })
    }
    return config
  },
  (error) => {
    if (loadingInstance) {
      loadingInstance.close()
      loadingInstance = null
    }
    return Promise.reject(error)
  }
)

instance.interceptors.response.use(
  (response) => {
    if (loadingInstance) {
      loadingInstance.close()
      loadingInstance = null
    }
    return response
  },
  async (error) => {
    if (loadingInstance) {
      loadingInstance.close()
      loadingInstance = null
    }

    const status = error.response ? error.response.status : null
    const originalRequest = error.config

    if (status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        try {
          // 用 instance 发请求会递归触发 401 拦截器，用原生 axios 明确只请求一次
          const res = await axios.post(
            `${instance.defaults.baseURL}/auth/refresh/`,
            { refresh: refreshToken }
          )
          const { access, refresh } = res.data
          localStorage.setItem('access_token', access)
          // 后端开启了 refresh token 轮换：必须同时保存新 refresh，旧的已被拉黑
          if (refresh) {
            localStorage.setItem('refresh_token', refresh)
          }
          originalRequest.headers['Authorization'] = `Bearer ${access}`
          return instance(originalRequest)
        } catch {
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          localStorage.removeItem('user')
          router.push('/login')
        }
      } else {
        router.push('/login')
      }
    } else if (status === 403) {
      ElMessage.error('权限不足，无法执行此操作')
    } else if (status >= 500) {
      ElMessage.error('服务器错误，请稍后再试')
    } else if (!error.response) {
      ElMessage.error('网络连接异常，请检查您的网络')
    } else {
      const errorMessage = error.response.data?.detail || '请求失败'
      ElMessage.error(errorMessage)
    }

    return Promise.reject(error)
  }
)

export default instance
