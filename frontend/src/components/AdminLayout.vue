<template>
  <div class="admin-page">
    <Header />

    <main class="admin-main">
      <el-row :gutter="24">
        <el-col :span="4" class="sidebar-col">
          <div class="sidebar-card">
            <el-menu :default-active="active" class="admin-menu">
              <el-menu-item
                v-for="item in menuItems"
                :key="item.index"
                :index="item.index"
                @click="$router.push(item.to)"
              >
                <el-icon><component :is="item.icon" /></el-icon>
                <span>{{ item.label }}</span>
              </el-menu-item>
            </el-menu>
          </div>
        </el-col>
        <el-col :span="20" class="content-col">
          <slot></slot>
        </el-col>
      </el-row>
    </main>

    <Footer />
  </div>
</template>

<script setup>
import { Odometer, Document, ChatDotRound, Message } from '@element-plus/icons-vue'
import Header from './Header.vue'
import Footer from './Footer.vue'

defineProps({
  active: {
    type: String,
    required: true
  }
})

const menuItems = [
  { index: 'dashboard', label: '仪表盘', to: '/admin', icon: Odometer },
  { index: 'articles', label: '文章管理', to: '/admin/articles', icon: Document },
  { index: 'comments', label: '评论管理', to: '/admin/comments', icon: ChatDotRound },
  { index: 'messages', label: '留言管理', to: '/admin/messages', icon: Message }
]
</script>

<style scoped>
.admin-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-page);
}

/* 内容区与首页导航对齐：满宽、左右各 20px */
.admin-main {
  flex: 1;
  width: 100%;
  padding: 2rem 20px;
}

/* ========== 侧边栏 ========== */
.sidebar-card {
  background: #fff;
  border-radius: var(--radius-md);
  padding: 0.75rem 0.6rem;
  box-shadow: var(--shadow-md);
  animation: fade-up 0.5s ease both;
}

.admin-menu {
  border-right: none;
}

.admin-menu :deep(.el-menu-item) {
  height: 48px;
  line-height: 48px;
  border-radius: var(--radius-sm);
  margin-bottom: 6px;
  color: var(--ink-700);
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

.admin-menu :deep(.el-menu-item .el-icon) {
  font-size: 1.1rem;
  transition: transform 0.3s ease;
}

.admin-menu :deep(.el-menu-item:hover) {
  background: var(--el-color-primary-light-9);
  color: var(--brand-primary);
  transform: translateX(5px);
}

.admin-menu :deep(.el-menu-item:hover .el-icon) {
  transform: scale(1.15);
}

.admin-menu :deep(.el-menu-item.is-active) {
  background: var(--brand-gradient);
  color: #fff;
  box-shadow: 0 6px 16px rgba(108, 92, 231, 0.35);
}

.admin-menu :deep(.el-menu-item.is-active .el-icon) {
  transform: scale(1.1);
}

@media (max-width: 900px) {
  .admin-main {
    padding: 1.25rem 20px;
  }

  .sidebar-col,
  .content-col {
    max-width: 100%;
    flex: 0 0 100%;
  }

  .sidebar-card {
    margin-bottom: 1rem;
  }

  .admin-menu :deep(.el-menu) {
    display: flex;
    flex-wrap: wrap;
  }
}
</style>
