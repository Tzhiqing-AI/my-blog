<template>
  <Layout>
    <div class="home">
      <main class="main container">
        <div class="content-wrapper">
          <section class="articles">
            <h2 class="section-title">最新文章</h2>
            <div v-if="loading" class="loading">加载中...</div>
            <div v-else-if="articles.length === 0" class="empty">暂无文章</div>
            <article
              v-else
              v-for="(article, index) in articles"
              :key="article.id"
              class="article-card"
              :style="{ animationDelay: `${Math.min(index, 8) * 0.08}s` }"
            >
              <router-link :to="`/article/${article.slug}`" class="article-link">
                <div class="article-badges">
                  <el-tag v-if="article.is_pinned" type="danger" size="small" effect="dark">置顶</el-tag>
                  <el-tag v-if="article.is_featured" type="warning" size="small" effect="dark">精选</el-tag>
                </div>
                <h3 class="article-title">{{ article.title }}</h3>
                <div class="article-meta">
                  <span class="meta-author">{{ article.author.username }}</span>
                  <span class="meta-dot">·</span>
                  <span>{{ formatDate(article.created_at) }}</span>
                  <template v-if="article.category">
                    <span class="meta-dot">·</span>
                    <span class="meta-category">{{ article.category.name }}</span>
                  </template>
                  <span class="meta-dot">·</span>
                  <span>阅读 {{ article.view_count }}</span>
                </div>
                <div v-if="article.cover_image" class="article-cover">
                  <LazyImage :src="article.cover_image" :alt="article.title" :eager="index < 2" />
                </div>
                <p class="article-summary">{{ article.summary }}</p>
              </router-link>
            </article>
            <div class="pagination" v-if="totalPages > 1">
              <el-pagination
                v-model:current-page="currentPage"
                :page-count="totalPages"
                layout="prev, pager, next"
                @current-change="handlePageChange"
              />
            </div>
          </section>

          <aside class="sidebar">
            <div class="sidebar-section">
              <h3 class="sidebar-title">分类</h3>
              <ul class="category-list">
                <li v-for="category in categories" :key="category.id">
                  <router-link :to="`/category/${category.slug}`">
                    <span>{{ category.name }}</span>
                    <span class="cat-count">{{ category.article_count }}</span>
                  </router-link>
                </li>
              </ul>
            </div>
            <div class="sidebar-section">
              <h3 class="sidebar-title">标签</h3>
              <div class="tags">
                <router-link v-for="tag in tags" :key="tag.id" :to="`/tag/${tag.slug}`" class="tag">
                  {{ tag.name }}
                </router-link>
              </div>
            </div>
          </aside>
        </div>
      </main>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import Layout from '@/components/Layout.vue'
import LazyImage from '@/components/LazyImage.vue'
import { fetchSidebarData } from '@/utils/sidebar'
import axios_instance from '@/api/axios_instance'

const articles = ref([])
const categories = ref([])
const tags = ref([])
const loading = ref(false)
const currentPage = ref(1)
const totalPages = ref(1)

const fetchArticles = async (page = 1) => {
  loading.value = true
  try {
    const response = await axios_instance.get('/articles/', { params: { page } })
    articles.value = response.data.results || response.data
    totalPages.value = Math.ceil((response.data.count || 0) / 10)
  } catch (error) {
    console.error('Fetch articles error:', error)
  } finally {
    loading.value = false
  }
}

const fetchSidebar = async () => {
  try {
    const data = await fetchSidebarData()
    categories.value = data.categories
    tags.value = data.tags
  } catch (error) {
    console.error('Fetch sidebar error:', error)
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

const handlePageChange = (page) => {
  currentPage.value = page
  fetchArticles(page)
}

onMounted(() => {
  fetchArticles()
  fetchSidebar()
})
</script>

<style scoped>
.main {
  padding: 2.5rem 1rem;
}

.content-wrapper {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 2.25rem;
}

/* ========== 区块标题：品牌色竖条强化层次 ========== */
.section-title {
  position: relative;
  font-size: 1.625rem;
  font-weight: 700;
  color: var(--ink-900);
  padding-left: 0.875rem;
  margin-bottom: 1.75rem;
}

.section-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 5px;
  height: 1.5rem;
  border-radius: 3px;
  background: var(--brand-gradient);
}

/* ========== 文章卡片 ========== */
.article-card {
  background: var(--bg-card);
  border-radius: var(--radius-md);
  padding: 2rem 2.25rem;
  margin-bottom: 1.75rem;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1),
    box-shadow 0.3s cubic-bezier(0.22, 1, 0.36, 1),
    border-color 0.3s ease;
  animation: fade-up 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.article-card:hover {
  transform: translateY(-5px);
  border-color: var(--el-color-primary-light-7);
  box-shadow: var(--shadow-lg);
}

.article-link {
  text-decoration: none;
  color: inherit;
  display: block;
}

.article-badges {
  margin-bottom: 0.75rem;
}

.article-badges .el-tag {
  margin-right: 0.5rem;
}

/* 标题：大号加粗，与正文形成强对比 */
.article-title {
  margin: 0 0 0.75rem;
  font-size: 1.4rem;
  font-weight: 700;
  line-height: 1.4;
  color: var(--ink-900);
  transition: color 0.25s ease;
}

.article-card:hover .article-title {
  color: var(--brand-primary);
}

/* 元信息：小号、浅色，用圆点分隔，降低视觉噪音 */
.article-meta {
  font-size: 0.8125rem;
  color: var(--ink-400);
  margin-bottom: 0.25rem;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
}

.meta-author {
  color: var(--ink-500);
  font-weight: 500;
}

.meta-category {
  color: var(--brand-primary);
}

.meta-dot {
  color: var(--ink-300);
}

/* 封面图：统一圆角与高度 */
.article-cover {
  margin: 1.1rem 0 1.25rem;
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.article-cover img {
  width: 100%;
  max-height: 320px;
  object-fit: cover;
  display: block;
  transition: transform 0.5s ease;
}

.article-card:hover .article-cover img {
  transform: scale(1.03);
}

/* 摘要：限三行，控制首页信息密度 */
.article-summary {
  color: var(--ink-500);
  font-size: 0.95rem;
  line-height: 1.85;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* ========== 侧边栏 ========== */
.sidebar-section {
  background: var(--bg-card);
  border-radius: var(--radius-md);
  padding: 1.5rem 1.625rem;
  margin-bottom: 1.5rem;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
  animation: fade-up 0.55s ease 0.15s both;
}

.sidebar-title {
  position: relative;
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--ink-900);
  padding-left: 0.7rem;
  margin-bottom: 1.1rem;
}

.sidebar-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 1rem;
  border-radius: 2px;
  background: var(--brand-gradient);
}

.category-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.category-list li {
  border-bottom: 1px solid var(--line);
}

.category-list li:last-child {
  border-bottom: none;
}

.category-list a {
  color: var(--ink-700);
  text-decoration: none;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.6rem 0.25rem;
  border-radius: 6px;
  transition: color 0.2s ease, background-color 0.2s ease, padding-left 0.2s ease;
}

.category-list a:hover {
  color: var(--brand-primary);
  background: var(--el-color-primary-light-9);
  padding-left: 0.6rem;
}

.cat-count {
  font-size: 0.75rem;
  color: var(--ink-400);
  background: var(--bg-page);
  padding: 0.1rem 0.55rem;
  border-radius: 10px;
  transition: background-color 0.2s ease, color 0.2s ease;
}

.category-list a:hover .cat-count {
  background: var(--el-color-primary-light-8);
  color: var(--brand-primary);
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.tag {
  padding: 0.3rem 0.8rem;
  background: var(--bg-page);
  border-radius: 6px;
  color: var(--ink-500);
  text-decoration: none;
  font-size: 0.8125rem;
  border: 1px solid transparent;
  transition: all 0.25s ease;
}

.tag:hover {
  background: var(--el-color-primary-light-9);
  color: var(--brand-primary);
  border-color: var(--el-color-primary-light-7);
  transform: translateY(-2px);
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 2.25rem;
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

@media (max-width: 768px) {
  .content-wrapper {
    grid-template-columns: 1fr;
  }

  .article-card {
    padding: 1.5rem 1.4rem;
  }
}
</style>
