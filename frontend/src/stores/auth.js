import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import instance from '../api/axios_instance'

export const useAuthStore = defineStore('auth', () => {
  const user = ref((() => {
    const data = localStorage.getItem('user')
    if (!data) return null
    try { return JSON.parse(data) } catch { return null }
  })())
  const accessToken = ref(localStorage.getItem('access_token') || null)
  const refreshToken = ref(localStorage.getItem('refresh_token') || null)

  const isAuthenticated = computed(() => !!accessToken.value)
  const isAdmin = computed(() => user.value?.is_staff || false)
  const username = computed(() => user.value?.username || '')

  function setTokens(access, refresh) {
    accessToken.value = access
    refreshToken.value = refresh
    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
  }

  function setUser(userData) {
    user.value = userData
    localStorage.setItem('user', JSON.stringify(userData))
  }

  async function login(username, password) {
    try {
      const response = await instance.post(`/auth/login/`, {
        username,
        password
      })
      const { access, refresh } = response.data
      setTokens(access, refresh)

      await fetchUserProfile()
      return { success: true }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data?.detail || '登录失败'
      }
    }
  }

  async function register(username, email, password, password_confirm) {
    try {
      const response = await instance.post(`/auth/register/`, {
        username,
        email,
        password,
        password_confirm
      })
      return { success: true, data: response.data }
    } catch (error) {
      return {
        success: false,
        error: error.response?.data || '注册失败'
      }
    }
  }

  async function logout() {
    // 以 localStorage 中的最新 refresh 为准（可能已被 401 拦截器轮换过）
    const token = localStorage.getItem('refresh_token')
    if (token) {
      const access = localStorage.getItem('access_token')
      const headers = access ? { Authorization: `Bearer ${access}` } : {}
      try {
        // 用原生 axios 发请求，避免触发 401 拦截器的刷新/重试链和错误提示
        await axios.post(`${instance.defaults.baseURL}/auth/logout/`, { refresh: token }, { headers })
      } catch {
        // token 已过期或已被拉黑属于预期情况，本地登录态照常清理即可
      }
    }
    accessToken.value = null
    refreshToken.value = null
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
  }

  async function fetchUserProfile() {
    try {
      const response = await instance.get(`/auth/profile/`, {
        headers: {
          Authorization: `Bearer ${accessToken.value}`
        }
      })
      setUser(response.data)
    } catch (error) {
      console.error('Fetch profile error:', error)
      if (error.response?.status === 401) {
        await refreshAccessToken()
      }
    }
  }

  async function refreshAccessToken() {
    try {
      const response = await instance.post(`/auth/refresh/`, {
        refresh: refreshToken.value
      })
      const { access, refresh } = response.data
      accessToken.value = access
      localStorage.setItem('access_token', access)
      if (refresh) {
        refreshToken.value = refresh
        localStorage.setItem('refresh_token', refresh)
      }
      return access
    } catch (error) {
      logout()
      return null
    }
  }

  return {
    user,
    accessToken,
    refreshToken,
    isAuthenticated,
    isAdmin,
    username,
    login,
    register,
    logout,
    fetchUserProfile,
    refreshAccessToken,
    setUser,
    setTokens
  }
})
