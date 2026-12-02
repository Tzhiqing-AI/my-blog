<template>
  <header class="header">
    <div class="container header-content">
      <h1 class="logo">
        <router-link to="/">{{ siteName }}</router-link>
      </h1>

      <div class="header-search">
        <el-input
          v-model="keyword"
          placeholder="搜索文章..."
          :prefix-icon="Search"
          clearable
          @keyup.enter="handleSearch"
          @clear="keyword = ''"
        />
      </div>

      <nav class="nav">
        <router-link to="/">首页</router-link>
        <router-link to="/guestbook">留言板</router-link>

        <el-tooltip :content="isDark ? '切换到亮色' : '切换到暗色'" placement="bottom">
          <el-button class="theme-toggle" :icon="isDark ? Sunny : Moon" text circle @click="handleToggleTheme" />
        </el-tooltip>

        <template v-if="authStore.isAuthenticated">
          <router-link to="/profile" class="user-info">
            <el-icon><UserFilled /></el-icon>
            <span>{{ authStore.user?.username }}</span>
          </router-link>
          <router-link v-if="authStore.isAdmin" to="/admin">管理后台</router-link>
          <span @click="handleLogout" class="logout-btn">退出</span>
        </template>
        <template v-else>
          <router-link to="/login">登录</router-link>
          <router-link to="/register">注册</router-link>
        </template>
      </nav>
    </div>
  </header>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'
import { Search, UserFilled, Moon, Sunny } from '@element-plus/icons-vue'
import { toggleTheme, getPreferredTheme } from '@/utils/theme'

const router = useRouter()
const authStore = useAuthStore()

// 站点名：frontend/.env.local 配 VITE_SITE_NAME 自定义，不配则默认 'My Blog'
const siteName = import.meta.env.VITE_SITE_NAME || 'My Blog'

const keyword = ref(router.currentRoute.value.query.q || '')

const isDark = ref(getPreferredTheme() === 'dark')
const handleToggleTheme = () => {
  isDark.value = toggleTheme() === 'dark'
}

const handleSearch = () => {
  const q = keyword.value.trim()
  if (q) {
    router.push({ name: 'Search', query: { q } })
  }
}

const handleLogout = async () => {
  await authStore.logout()
  ElMessage.success('已退出登录')
  router.push('/')
}
</script>

<style scoped>
.header {
  position: relative;
  background: linear-gradient(120deg, #232038 0%, #3b3170 100%);
  color: #fff;
  padding: 1rem 0;
}

.container {
  width: 100%;
  max-width: none;
  margin: 0;
  padding: 0 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

.logo {
  font-size: 1.5rem;
  margin: 0;
  white-space: nowrap;
}

.logo a {
  color: #fff;
  text-decoration: none;
}

.header-search {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 320px;
  max-width: 34vw;
}

.header-search :deep(.el-input__wrapper) {
  border-radius: 20px;
}

/* 中等宽度屏收窄搜索框，避免与右侧菜单交叠 */
@media (max-width: 1280px) and (min-width: 901px) {
  .header-search {
    width: 240px;
  }
}

.nav {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  white-space: nowrap;
  justify-self: end;
}

.nav a {
  color: #fff;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.nav a:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.nav a.router-link-exact-active {
  background-color: rgba(255, 255, 255, 0.2);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  color: #fff;
  padding: 0.5rem 1rem;
  font-weight: 500;
}

.logout-btn {
  color: #fff;
  cursor: pointer;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.logout-btn:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.theme-toggle {
  color: #fff !important;
  border-color: rgba(255, 255, 255, 0.35);
}

.theme-toggle:hover {
  background-color: rgba(255, 255, 255, 0.15) !important;
}

@media (max-width: 900px) {
  .header-content {
    flex-wrap: wrap;
    gap: 0.75rem;
  }

  .header-search {
    position: static;
    transform: none;
    order: 3;
    flex-basis: 100%;
    width: 100%;
    max-width: none;
  }

  .nav {
    margin-left: auto;
    flex-wrap: wrap;
    justify-content: flex-end;
  }
}
</style>
