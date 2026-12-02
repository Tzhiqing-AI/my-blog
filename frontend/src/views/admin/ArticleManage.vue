<template>
  <AdminLayout active="articles">
    <el-card class="content-card">
      <template #header>
        <div class="card-header">
          <h3>文章管理</h3>
          <el-button type="primary" @click="$router.push('/admin/articles/create')">
            创建文章
          </el-button>
        </div>
      </template>
      <el-table :data="articles" stripe v-loading="loading">
        <el-table-column prop="title" label="标题" min-width="300">
          <template #default="{ row }">
            <span class="title-link" @click="handleEdit(row.id)">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="author.username" label="作者" width="120" />
        <el-table-column prop="category_name" label="分类" width="120">
          <template #default="{ row }">{{ row.category_name || '—' }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'published' ? 'success' : 'info'">
              {{ row.status === 'published' ? '已发布' : '草稿' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="view_count" label="阅读量" width="100" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="190">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row.id)">编辑</el-button>
            <router-link
              v-if="row.status === 'published' && row.slug"
              :to="`/article/${row.slug}`"
              target="_blank"
              class="view-link"
            >查看</router-link>
            <el-button type="danger" link @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="currentPage"
        :page-count="totalPages"
        layout="prev, pager, next"
        @current-change="fetchArticles"
        class="pagination"
      />
    </el-card>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage, ElMessageBox } from 'element-plus'
import AdminLayout from '@/components/AdminLayout.vue'
import axios_instance from '@/api/axios_instance'

const router = useRouter()
const authStore = useAuthStore()

const articles = ref([])
const loading = ref(false)
const currentPage = ref(1)
const totalPages = ref(1)

const fetchArticles = async (page = 1) => {
  loading.value = true
  try {
    const response = await axios_instance.get('/articles/', {
      params: { page }
    })
    articles.value = response.data.results || response.data
    totalPages.value = Math.ceil((response.data.count || 0) / 10)
  } catch (error) {
    console.error('Fetch articles error:', error)
  } finally {
    loading.value = false
  }
}

const handleEdit = (id) => {
  router.push(`/admin/articles/${id}/edit`)
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这篇文章吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios_instance.delete(`/articles/${id}/`)
    ElMessage.success('删除成功')
    fetchArticles()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('zh-CN')
}

onMounted(() => {
  if (!authStore.isAuthenticated || !authStore.isAdmin) {
    router.push('/login')
  }
  fetchArticles()
})
</script>

<style scoped>
.content-card {
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-md);
  animation: fade-up 0.5s ease 0.1s both;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
}

.title-link {
  color: var(--brand-primary);
  cursor: pointer;
}

.title-link:hover {
  text-decoration: underline;
}

.view-link {
  font-size: 12px;
  color: var(--brand-primary);
  text-decoration: none;
  margin: 0 8px;
}

.view-link:hover {
  text-decoration: underline;
}

.pagination {
  margin-top: 20px;
  justify-content: center;
}
</style>
