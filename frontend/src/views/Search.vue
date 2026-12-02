<template>
  <Layout>
    <div class="search-page">
      <main class="main container">
        <nav class="breadcrumb">
          <router-link to="/">首页</router-link>
          <span class="separator">/</span>
          <span class="current">搜索</span>
        </nav>

        <div class="search-box">
          <el-input
            v-model="searchQuery"
            placeholder="搜索文章..."
            size="large"
            clearable
            @keyup.enter="handleSearch"
          >
            <template #append>
              <el-button type="primary" @click="handleSearch">搜索</el-button>
            </template>
          </el-input>
        </div>

        <h2 v-if="query" class="result-title">搜索结果：{{ query }}</h2>
        <div v-if="loading" class="loading">搜索中...</div>
        <div v-else-if="articles.length === 0 && query" class="empty">
          <p>未找到与“{{ query }}”相关的文章</p>
          <div class="empty-actions">
            <router-link to="/" class="back-link">返回首页</router-link>
            <router-link to="/guestbook" class="back-link">去留言板问问</router-link>
          </div>
        </div>
        <div v-else-if="articles.length === 0" class="empty">
          <p>请输入搜索关键词</p>
          <router-link to="/" class="back-link">返回首页</router-link>
        </div>
        <div v-else class="articles">
          <article v-for="article in articles" :key="article.id" class="article-card">
            <router-link :to="`/article/${article.slug}`" class="article-link">
              <h3 class="article-title" v-html="sanitize(article.highlighted_title || article.title)"></h3>
              <div class="article-meta">
                <span>{{ article.author.username }}</span>
                <span class="meta-dot">·</span>
                <span>{{ formatDate(article.created_at) }}</span>
                <span class="meta-dot">·</span>
                <span>阅读 {{ article.view_count }}</span>
              </div>
              <p class="article-summary" v-html="sanitize(article.highlighted_summary || article.summary)"></p>
            </router-link>
          </article>
        </div>
      </main>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import Layout from '@/components/Layout.vue'
import axios_instance from '@/api/axios_instance'
import { ElMessage } from 'element-plus'
import DOMPurify from 'dompurify'

const route = useRoute()
const router = useRouter()

const searchQuery = ref(route.query.q || '')
const query = ref('')
const articles = ref([])
const loading = ref(false)

// 后端已把搜索词包进 <mark>，前端再过一道 DOMPurify 防 XSS（与 Article.vue 同策略）
const sanitize = (html) => DOMPurify.sanitize(html)

const fetchSearchResults = async (keyword) => {
  if (!keyword) return

  loading.value = true
  query.value = keyword
  try {
    const response = await axios_instance.get('/search/', {
      params: { q: keyword }
    })
    articles.value = response.data.results || response.data
  } catch (error) {
    console.error('Search error:', error)
    ElMessage.error('搜索失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    router.push({ name: 'Search', query: { q: searchQuery.value } })
    fetchSearchResults(searchQuery.value)
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

let debounceTimer = null

watch(searchQuery, (newVal) => {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    if (newVal.trim()) {
      router.push({ name: 'Search', query: { q: newVal } })
      fetchSearchResults(newVal)
    }
  }, 500)
})

onMounted(() => {
  // 初始值已从 URL 读取，watch 不会因初始赋值重复触发，这里只取一次数据
  if (route.query.q) {
    fetchSearchResults(searchQuery.value)
  }
})
</script>

<style scoped>
.main {
  padding: 2.5rem 1rem;
  max-width: 860px;
}

.breadcrumb {
  font-size: 0.875rem;
  color: var(--ink-400);
  margin-bottom: 1.25rem;
}

.breadcrumb a {
  color: var(--ink-500);
  text-decoration: none;
}

.breadcrumb a:hover {
  color: var(--brand-primary);
}

.separator {
  margin: 0 0.5rem;
  color: var(--ink-300);
}

.search-box {
  margin: 0 auto 2rem;
}

.result-title {
  position: relative;
  font-size: 1.4rem;
  font-weight: 700;
  color: var(--ink-900);
  padding-left: 0.875rem;
  margin-bottom: 1.5rem;
}

.result-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 5px;
  height: 1.3rem;
  border-radius: 3px;
  background: var(--brand-gradient);
}

.article-card {
  background: var(--bg-card);
  border-radius: var(--radius-md);
  padding: 1.75rem 2rem;
  margin-bottom: 1.5rem;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1),
    box-shadow 0.3s cubic-bezier(0.22, 1, 0.36, 1),
    border-color 0.3s ease;
}

.article-card:hover {
  transform: translateY(-4px);
  border-color: var(--el-color-primary-light-7);
  box-shadow: var(--shadow-lg);
}

.article-link {
  text-decoration: none;
  color: inherit;
  display: block;
}

.article-title {
  margin: 0 0 0.6rem;
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--ink-900);
  transition: color 0.25s ease;
}

.article-card:hover .article-title {
  color: var(--brand-primary);
}

.article-meta {
  font-size: 0.8125rem;
  color: var(--ink-400);
  display: flex;
  align-items: center;
  gap: 0.4rem;
  margin-bottom: 0.25rem;
}

.meta-dot {
  color: var(--ink-300);
}

.article-summary {
  color: var(--ink-500);
  font-size: 0.95rem;
  line-height: 1.8;
  margin: 0.5rem 0 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.loading,
.empty {
  text-align: center;
  padding: 3rem 2rem;
  color: var(--ink-400);
  background: var(--bg-card);
  border-radius: var(--radius-md);
  border: 1px solid var(--line);
}

.empty p {
  margin: 0 0 1rem;
}

.empty-actions {
  display: flex;
  justify-content: center;
  gap: 1.5rem;
}

.back-link {
  display: inline-block;
  color: var(--brand-primary);
  text-decoration: none;
  font-size: 0.9rem;
}

.back-link:hover {
  text-decoration: underline;
}
</style>
