<template>
  <Layout>
    <div class="category-page">
      <main class="main container">
        <nav class="breadcrumb">
          <router-link to="/">首页</router-link>
          <span class="separator">/</span>
          <span class="current">分类：{{ categoryName }}</span>
        </nav>

        <h2 class="page-title">分类：{{ categoryName }}</h2>
        <div v-if="loading" class="loading">加载中...</div>
        <div v-else-if="articles.length === 0" class="empty">
          <p>该分类下暂无文章</p>
          <router-link to="/" class="back-link">返回首页</router-link>
        </div>
        <div v-else class="articles">
          <article v-for="article in articles" :key="article.id" class="article-card">
            <router-link :to="`/article/${article.slug}`" class="article-link">
              <h3 class="article-title">{{ article.title }}</h3>
              <div class="article-meta">
                <span>{{ article.author.username }}</span>
                <span class="meta-dot">·</span>
                <span>{{ formatDate(article.created_at) }}</span>
                <span class="meta-dot">·</span>
                <span>阅读 {{ article.view_count }}</span>
              </div>
              <p class="article-summary">{{ article.summary }}</p>
            </router-link>
          </article>
        </div>
      </main>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import Layout from '@/components/Layout.vue'
import axios_instance from '@/api/axios_instance'

const route = useRoute()

const articles = ref([])
const categoryName = ref('')
const loading = ref(false)

const fetchCategoryName = async () => {
  try {
    const res = await axios_instance.get(`/categories/${route.params.slug}/`)
    categoryName.value = res.data.name
  } catch {
    categoryName.value = route.params.slug
  }
}

const fetchArticles = async () => {
  loading.value = true
  try {
    const response = await axios_instance.get('/articles/', {
      params: { category: route.params.slug }
    })
    articles.value = response.data.results || response.data
  } catch (error) {
    console.error('Fetch articles error:', error)
  } finally {
    loading.value = false
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  fetchCategoryName()
  fetchArticles()
})
</script>

<style scoped>
.main {
  padding: 2.5rem 1rem;
}

.breadcrumb {
  font-size: 0.875rem;
  color: var(--ink-400);
  margin-bottom: 1rem;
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

.page-title {
  position: relative;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--ink-900);
  padding-left: 0.875rem;
  margin-bottom: 1.75rem;
}

.page-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 5px;
  height: 1.4rem;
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
