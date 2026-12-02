<template>
  <AdminLayout active="dashboard">
    <div class="dashboard-content">
      <!-- 欢迎横幅 -->
      <div class="welcome-banner">
        <div class="welcome-text">
          <h2>欢迎回来，{{ authStore.username || '管理员' }}</h2>
          <p>今天是 {{ today }}，祝你创作愉快</p>
        </div>
        <div class="welcome-decoration"></div>
      </div>

      <!-- 统计卡片 -->
      <el-row :gutter="20" class="stat-row">
        <el-col v-for="(card, index) in statCards" :key="card.key" :span="6">
          <div
            class="stat-card"
            :style="{ animationDelay: `${0.15 + index * 0.1}s` }"
          >
            <div class="stat-icon" :style="{ background: card.bg, color: card.color }">
              <el-icon :size="26"><component :is="card.icon" /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value" :style="{ color: card.color }">
                {{ animatedStats[card.key] }}
              </div>
              <div class="stat-title">{{ card.title }}</div>
            </div>
          </div>
        </el-col>
      </el-row>

      <!-- 快捷操作 -->
      <el-card class="quick-card">
        <template #header>
          <h3>快捷操作</h3>
        </template>
        <div class="quick-actions">
          <router-link to="/admin/articles/create" class="quick-item">
            <el-icon :size="22"><EditPen /></el-icon>
            <span>写新文章</span>
          </router-link>
          <router-link to="/admin/articles" class="quick-item">
            <el-icon :size="22"><Files /></el-icon>
            <span>管理文章</span>
          </router-link>
          <router-link to="/admin/comments" class="quick-item">
            <el-icon :size="22"><ChatLineSquare /></el-icon>
            <span>审核评论</span>
          </router-link>
          <router-link to="/admin/messages" class="quick-item">
            <el-icon :size="22"><Notebook /></el-icon>
            <span>审核留言</span>
          </router-link>
        </div>
      </el-card>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  Document,
  ChatDotRound,
  Message,
  EditPen,
  Files,
  ChatLineSquare,
  Notebook,
  User
} from '@element-plus/icons-vue'
import AdminLayout from '@/components/AdminLayout.vue'
import axios_instance from '@/api/axios_instance'

const router = useRouter()
const authStore = useAuthStore()

const stats = reactive({
  articles: 0,
  comments: 0,
  messages: 0,
  users: 0
})

// 动画显示的数值（从 0 滚动到真实值）
const animatedStats = reactive({
  articles: 0,
  comments: 0,
  messages: 0,
  users: 0
})

const statCards = [
  { key: 'articles', title: '文章总数', icon: Document, color: '#6c5ce7', bg: 'rgba(108, 92, 231, 0.12)' },
  { key: 'comments', title: '评论总数', icon: ChatDotRound, color: '#00b894', bg: 'rgba(0, 184, 148, 0.12)' },
  { key: 'messages', title: '留言总数', icon: Message, color: '#e84393', bg: 'rgba(232, 67, 147, 0.12)' },
  { key: 'users', title: '用户总数', icon: User, color: '#0984e3', bg: 'rgba(9, 132, 227, 0.12)' }
]

const today = new Date().toLocaleDateString('zh-CN', {
  year: 'numeric',
  month: 'long',
  day: 'numeric',
  weekday: 'long'
})

// 数字滚动动画（easeOutCubic 缓动）
const animateCount = (key, target) => {
  const duration = 900
  const start = performance.now()
  const tick = (now) => {
    const progress = Math.min((now - start) / duration, 1)
    const eased = 1 - Math.pow(1 - progress, 3)
    animatedStats[key] = Math.round(eased * target)
    if (progress < 1) requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}

const fetchStats = async () => {
  try {
    const res = await axios_instance.get('/stats/')
    stats.articles = res.data.articles || 0
    stats.comments = res.data.comments || 0
    stats.messages = res.data.messages || 0
    stats.users = res.data.users || 0
    // 逐个触发数字滚动
    Object.keys(animatedStats).forEach((key, i) => {
      setTimeout(() => animateCount(key, stats[key]), i * 120)
    })
  } catch (error) {
    console.error('Fetch stats error:', error)
  }
}

onMounted(() => {
  if (!authStore.isAuthenticated || !authStore.isAdmin) {
    router.push('/login')
  }
  fetchStats()
})
</script>

<style scoped>
/* ========== 欢迎横幅 ========== */
.welcome-banner {
  position: relative;
  background: var(--brand-gradient);
  border-radius: var(--radius-md);
  padding: 1.75rem 2rem;
  color: #fff;
  margin-bottom: 1.5rem;
  overflow: hidden;
  animation: fade-up 0.55s ease 0.05s both;
}

.welcome-text h2 {
  font-size: 1.4rem;
  margin-bottom: 0.4rem;
}

.welcome-text p {
  opacity: 0.9;
  font-size: 0.9rem;
}

.welcome-decoration {
  position: absolute;
  right: -30px;
  top: -60px;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.12);
}

.welcome-decoration::after {
  content: '';
  position: absolute;
  right: 20px;
  bottom: -90px;
  width: 140px;
  height: 140px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
}

/* ========== 统计卡片 ========== */
.stat-row {
  margin-bottom: 1.5rem;
}

.stat-card {
  background: #fff;
  border-radius: var(--radius-md);
  padding: 1.5rem 1.4rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  box-shadow: var(--shadow-md);
  border: 1px solid var(--line);
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.3s ease;
  animation: fade-up 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.stat-card:hover {
  transform: translateY(-6px);
  box-shadow: var(--shadow-lg);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: transform 0.3s ease;
}

.stat-card:hover .stat-icon {
  transform: rotate(-6deg) scale(1.08);
}

.stat-value {
  font-size: 1.8rem;
  font-weight: 700;
  line-height: 1.2;
  font-variant-numeric: tabular-nums;
}

.stat-title {
  font-size: 0.85rem;
  color: var(--ink-400);
  margin-top: 2px;
}

/* ========== 快捷操作 ========== */
.quick-card {
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-md);
  animation: fade-up 0.55s ease 0.5s both;
}

.quick-card h3 {
  margin: 0;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
}

.quick-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.6rem;
  padding: 1.5rem 0.5rem;
  border-radius: var(--radius-sm);
  color: var(--ink-500);
  text-decoration: none;
  font-size: 0.875rem;
  border: 1px solid var(--line);
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

.quick-item:hover {
  color: var(--brand-primary);
  border-color: var(--el-color-primary-light-7);
  background: var(--el-color-primary-light-9);
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.quick-item .el-icon {
  transition: transform 0.3s ease;
}

.quick-item:hover .el-icon {
  transform: scale(1.15);
}
</style>
