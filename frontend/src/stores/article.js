import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios_instance from '@/api/axios_instance'
import { useAuthStore } from './auth'

export const useArticleStore = defineStore('article', () => {
  const articles = ref([])
  const currentArticle = ref(null)
  const totalPages = ref(1)
  const currentPage = ref(1)
  const loading = ref(false)
  const error = ref(null)

  async function fetchArticles(page = 1, category = null, tag = null) {
    loading.value = true
    error.value = null
    try {
      const params = { page }
      if (category) params.category = category
      if (tag) params.tag = tag

      const response = await axios_instance.get(`/articles/`, { params })
      articles.value = response.data.results || response.data
      totalPages.value = response.data.count ? Math.ceil(response.data.count / 10) : 1
      currentPage.value = page
    } catch (err) {
      error.value = err.message
    } finally {
      loading.value = false
    }
  }

  async function fetchArticle(slug) {
    loading.value = true
    error.value = null
    try {
      const response = await axios_instance.get(`/articles/${slug}/`)
      currentArticle.value = response.data
    } catch (err) {
      error.value = err.message
    } finally {
      loading.value = false
    }
  }

  async function fetchFeaturedArticles() {
    try {
      const response = await axios_instance.get(`/articles/featured/`)
      return response.data
    } catch (err) {
      console.error('Fetch featured articles error:', err)
      return []
    }
  }

  async function createArticle(articleData) {
    const authStore = useAuthStore()
    error.value = null
    try {
      const response = await axios_instance.post(`/articles/`, articleData, {
        headers: {
          Authorization: `Bearer ${authStore.accessToken}`
        }
      })
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data || '创建文章失败'
      return { success: false, error: err.response?.data || '创建文章失败' }
    }
  }

  async function updateArticle(id, articleData) {
    const authStore = useAuthStore()
    error.value = null
    try {
      const response = await axios_instance.put(`/articles/${id}/`, articleData, {
        headers: {
          Authorization: `Bearer ${authStore.accessToken}`
        }
      })
      return { success: true, data: response.data }
    } catch (err) {
      error.value = err.response?.data || '更新文章失败'
      return { success: false, error: err.response?.data || '更新文章失败' }
    }
  }

  async function deleteArticle(id) {
    const authStore = useAuthStore()
    error.value = null
    try {
      await axios_instance.delete(`/articles/${id}/`, {
        headers: {
          Authorization: `Bearer ${authStore.accessToken}`
        }
      })
      return { success: true }
    } catch (err) {
      error.value = err.response?.data || '删除文章失败'
      return { success: false, error: err.response?.data || '删除文章失败' }
    }
  }

  return {
    articles,
    currentArticle,
    totalPages,
    currentPage,
    loading,
    error,
    fetchArticles,
    fetchArticle,
    fetchFeaturedArticles,
    createArticle,
    updateArticle,
    deleteArticle
  }
})
