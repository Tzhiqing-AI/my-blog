<template>
  <Layout>
    <div class="article-page" v-if="article">
      <main class="main container">
        <article class="article-detail">
          <nav class="breadcrumb">
            <router-link to="/">首页</router-link>
            <template v-if="article.category">
              <span class="separator">/</span>
              <router-link :to="`/category/${article.category.slug}`">
                {{ article.category.name }}
              </router-link>
            </template>
            <span class="separator">/</span>
            <span class="current">正文</span>
          </nav>
          <h1 class="article-title">{{ article.title }}</h1>
          <div class="article-meta">
            <span>作者：{{ article.author.username }}</span>
            <span>发布时间：{{ formatDate(article.created_at) }}</span>
            <span v-if="article.category">
              分类：
              <router-link :to="`/category/${article.category.slug}`" class="meta-category">
                {{ article.category.name }}
              </router-link>
            </span>
            <span>阅读量：{{ article.view_count }}</span>
            <span>点赞数：{{ article.like_count }}</span>
          </div>
          <div class="article-tags" v-if="article.tags && article.tags.length">
            <router-link v-for="tag in article.tags" :key="tag.id" :to="`/tag/${tag.slug}`" class="tag">
              {{ tag.name }}
            </router-link>
          </div>
          <div class="article-actions">
            <el-button :type="article.is_liked ? 'primary' : 'default'" @click="toggleLike" :icon="Pointer">点赞 {{ article.like_count }}</el-button>
            <el-button :type="article.is_favorited ? 'warning' : 'default'" @click="toggleFavorite" :icon="Star">收藏</el-button>
            <el-tag v-if="article.is_featured" type="warning">精选</el-tag>
            <el-tag v-if="article.is_pinned" type="danger">置顶</el-tag>
          </div>
          <div class="article-content" v-html="sanitizedContent"></div>

          <section class="comments">
            <h3>评论 ({{ comments.length }})</h3>
            <div v-if="authStore.isAuthenticated" class="comment-form">
              <el-input v-model="newComment" type="textarea" placeholder="写下你的评论..." :rows="3" />
              <el-button type="primary" @click="submitComment" :loading="submitting">提交评论</el-button>
            </div>
            <div v-else class="login-tip">
              <router-link to="/login">登录</router-link>后发表评论
            </div>
            <div class="comment-list">
              <div v-for="comment in comments" :key="comment.id" class="comment-item">
                <div class="comment-header">
                  <span class="comment-author">{{ comment.author.username }}</span>
                  <span class="comment-date">{{ formatDate(comment.created_at) }}</span>
                </div>
                <div class="comment-content">{{ comment.content }}</div>
              </div>
            </div>
          </section>
        </article>
      </main>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import DOMPurify from 'dompurify'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Layout from '@/components/Layout.vue'
import axios_instance from '@/api/axios_instance'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'
import hljs from 'highlight.js'
import { Pointer, Star } from '@element-plus/icons-vue'

marked.setOptions({
  highlight: (code, lang) => {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return code
  }
})

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const article = ref(null)
const sanitizedContent = computed(() => article.value ? DOMPurify.sanitize(article.value.content_html) : '')
const comments = ref([])
const newComment = ref('')
const submitting = ref(false)

const fetchArticle = async () => {
  try {
    const response = await axios_instance.get(`/articles/${route.params.slug}/`)
    article.value = response.data
  } catch (error) {
    console.error('Fetch article error:', error)
    router.push('/')
  }
}

const fetchComments = async () => {
  try {
    const response = await axios_instance.get(`/articles/${route.params.slug}/comments/`)
    comments.value = response.data
  } catch (error) {
    console.error('Fetch comments error:', error)
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

const toggleLike = async () => {
  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    return
  }
  try {
    const response = await axios_instance.post(`/articles/${article.value.id}/like/`)
    article.value.is_liked = response.data.liked
    article.value.like_count = response.data.like_count
    ElMessage.success(response.data.message)
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const toggleFavorite = async () => {
  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    return
  }
  try {
    const response = await axios_instance.post(`/articles/${article.value.id}/favorite/`)
    article.value.is_favorited = response.data.favorited
    ElMessage.success(response.data.message)
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const submitComment = async () => {
  if (!newComment.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }

  submitting.value = true
  try {
    await axios_instance.post('/comments/', {
      content: newComment.value,
      article: article.value.id
    })
    ElMessage.success('评论提交成功')
    newComment.value = ''
    fetchComments()
  } catch (error) {
    ElMessage.error('评论提交失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchArticle()
  fetchComments()
})
</script>

<style scoped>
.article-page {
  min-height: 100vh;
}

.main {
  padding: 2rem 1rem;
}

.article-detail {
  background: #fff;
  border-radius: var(--radius-md);
  padding: 2rem;
  box-shadow: var(--shadow-md);
}

.breadcrumb {
  font-size: 0.85rem;
  color: var(--ink-400);
  margin-bottom: 1rem;
}

.breadcrumb a {
  color: var(--ink-500);
  text-decoration: none;
  transition: color 0.2s ease;
}

.breadcrumb a:hover {
  color: var(--brand-primary);
}

.breadcrumb .separator {
  margin: 0 0.5rem;
  color: var(--ink-300);
}

.breadcrumb .current {
  color: var(--ink-400);
}

.meta-category {
  color: var(--brand-primary);
  text-decoration: none;
}

.meta-category:hover {
  text-decoration: underline;
}

.article-title {
  margin: 0 0 1rem;
}

.article-meta {
  color: #666;
  font-size: 0.875rem;
  margin-bottom: 1rem;
}

.article-meta span {
  margin-right: 1rem;
}

.article-tags {
  margin-bottom: 1rem;
}

.article-actions {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
  align-items: center;
}

.tag {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  background: #f0f0f0;
  border-radius: 4px;
  color: #333;
  text-decoration: none;
  font-size: 0.875rem;
  margin-right: 0.5rem;
}

.article-content {
  line-height: 1.8;
  margin: 2rem 0;
}

.article-content :deep(pre) {
  background: #f4f4f4;
  padding: 1rem;
  border-radius: 4px;
  overflow-x: auto;
}

.comments {
  margin-top: 3rem;
  padding-top: 2rem;
  border-top: 1px solid #eee;
}

.comments h3 {
  margin-bottom: 1.5rem;
}

.comment-form {
  margin-bottom: 2rem;
}

.comment-form .el-button {
  margin-top: 1rem;
}

.login-tip {
  text-align: center;
  padding: 1rem;
  background: #f9f9f9;
  border-radius: 4px;
  margin-bottom: 2rem;
}

.comment-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.comment-item {
  padding: 1rem;
  background: #f9f9f9;
  border-radius: 4px;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.comment-author {
  font-weight: 600;
}

.comment-date {
  color: #666;
  font-size: 0.875rem;
}

.comment-content {
  line-height: 1.6;
}
</style>
