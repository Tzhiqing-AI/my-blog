<template>
  <AdminLayout active="messages">
    <el-card class="content-card">
      <template #header>
        <div class="card-header">
          <h3>留言管理</h3>
          <router-link to="/guestbook" class="guestbook-link">前往留言板 ↗</router-link>
        </div>
      </template>

      <el-radio-group v-model="statusFilter" class="filter-tabs" @change="handleFilterChange">
        <el-radio-button value="">全部</el-radio-button>
        <el-radio-button value="pending">待审核</el-radio-button>
        <el-radio-button value="approved">已通过</el-radio-button>
        <el-radio-button value="rejected">已拒绝</el-radio-button>
      </el-radio-group>

      <el-table :data="messages" stripe v-loading="loading" style="margin-top: 16px">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="content" label="留言内容" min-width="320" show-overflow-tooltip />
        <el-table-column prop="author.username" label="留言人" width="130">
          <template #default="{ row }">{{ row.author?.username || '匿名' }}</template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType[row.status] || 'info'">
              {{ statusText[row.status] || row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="留言时间" width="180">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="170">
          <template #default="{ row }">
            <el-button
              v-if="row.status !== 'approved'"
              type="success"
              link
              @click="handleApprove(row.id)"
            >通过</el-button>
            <el-button
              v-if="row.status !== 'rejected'"
              type="danger"
              link
              @click="handleReject(row.id)"
            >拒绝</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        :page-count="totalPages"
        layout="prev, pager, next"
        @current-change="fetchMessages"
        class="pagination"
      />
    </el-card>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'
import AdminLayout from '@/components/AdminLayout.vue'
import axios_instance from '@/api/axios_instance'

const router = useRouter()
const authStore = useAuthStore()

const messages = ref([])
const loading = ref(false)
const currentPage = ref(1)
const totalPages = ref(1)
const statusFilter = ref('pending')

const statusType = { pending: 'warning', approved: 'success', rejected: 'danger' }
const statusText = { pending: '待审核', approved: '已通过', rejected: '已拒绝' }

const fetchMessages = async (page = 1) => {
  loading.value = true
  try {
    const params = { page }
    if (statusFilter.value) params.status = statusFilter.value
    const response = await axios_instance.get('/messages/', { params })
    messages.value = response.data.results || response.data
    totalPages.value = Math.ceil((response.data.count || 0) / 10)
  } catch (error) {
    console.error('Fetch messages error:', error)
  } finally {
    loading.value = false
  }
}

const handleFilterChange = () => {
  currentPage.value = 1
  fetchMessages(1)
}

const handleApprove = async (id) => {
  try {
    await axios_instance.post(`/messages/${id}/approve/`)
    ElMessage.success('留言已通过')
    fetchMessages(currentPage.value)
  } catch {
    ElMessage.error('操作失败')
  }
}

const handleReject = async (id) => {
  try {
    await axios_instance.post(`/messages/${id}/reject/`)
    ElMessage.success('留言已拒绝')
    fetchMessages(currentPage.value)
  } catch {
    ElMessage.error('操作失败')
  }
}

const formatDate = (dateString) => new Date(dateString).toLocaleString('zh-CN')

onMounted(() => {
  if (!authStore.isAuthenticated || !authStore.isAdmin) {
    router.push('/login')
    return
  }
  fetchMessages()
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

.guestbook-link {
  font-size: 0.875rem;
  color: var(--brand-primary);
  text-decoration: none;
}

.guestbook-link:hover {
  text-decoration: underline;
}

.pagination {
  margin-top: 20px;
  justify-content: center;
}
</style>
