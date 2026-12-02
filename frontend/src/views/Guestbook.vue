<template>
  <Layout>
    <div class="guestbook-page">
      <main class="main container">
        <div class="page-head">
          <h2>留言板</h2>
          <router-link v-if="authStore.isAdmin" to="/admin/messages" class="manage-link">
            留言管理 ↗
          </router-link>
        </div>

        <div class="message-form" v-if="authStore.isAuthenticated">
          <el-input
            v-model="newMessage"
            type="textarea"
            :rows="4"
            placeholder="写下你的留言..."
          />
          <el-button type="primary" @click="submitMessage" :loading="submitting">
            提交留言
          </el-button>
        </div>
        <div v-else class="login-tip">
          <router-link to="/login">登录</router-link>后发表留言
        </div>

        <div class="message-list">
          <div v-if="messages.length === 0" class="empty-tip">
            还没有留言，来做第一个留言的人吧
          </div>
          <div v-for="message in messages" :key="message.id" class="message-item">
            <div class="message-header">
              <span class="message-author">{{ message.author.username }}</span>
              <span class="message-date">{{ formatDate(message.created_at) }}</span>
              <span v-if="message.status !== 'approved'" :class="['message-status', message.status]">
                {{ message.status === 'pending' ? '待审核' : '已拒绝' }}
              </span>
            </div>
            <div class="message-content">{{ message.content }}</div>
            <div v-if="authStore.isAdmin && message.status !== 'approved'" class="message-actions">
              <el-button
                v-if="message.status === 'pending'"
                size="small"
                type="success"
                @click="approveMessage(message.id)"
              >
                通过
              </el-button>
              <el-button
                v-if="message.status === 'pending'"
                size="small"
                type="danger"
                @click="rejectMessage(message.id)"
              >
                拒绝
              </el-button>
            </div>
          </div>
        </div>
      </main>
    </div>
  </Layout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import Layout from '@/components/Layout.vue'
import axios_instance from '@/api/axios_instance'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()

const messages = ref([])
const newMessage = ref('')
const submitting = ref(false)

const fetchMessages = async () => {
  try {
    const response = await axios_instance.get('/messages/')
    messages.value = response.data.results || response.data
  } catch (error) {
    console.error('Fetch messages error:', error)
  }
}

const submitMessage = async () => {
  if (!newMessage.value.trim()) {
    ElMessage.warning('请输入留言内容')
    return
  }

  submitting.value = true
  try {
    await axios_instance.post('/messages/', {
      content: newMessage.value
    })
    ElMessage.success('留言提交成功')
    newMessage.value = ''
    fetchMessages()
  } catch (error) {
    ElMessage.error('留言提交失败')
  } finally {
    submitting.value = false
  }
}

const approveMessage = async (id) => {
  try {
    await axios_instance.post(`/messages/${id}/approve/`)
    ElMessage.success('留言已通过')
    fetchMessages()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const rejectMessage = async (id) => {
  try {
    await axios_instance.post(`/messages/${id}/reject/`)
    ElMessage.success('留言已拒绝')
    fetchMessages()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  fetchMessages()
})
</script>

<style scoped>
.main {
  padding: 2.5rem 1rem;
}

.page-head {
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.main h2 {
  position: relative;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--ink-900);
  padding-left: 0.875rem;
  margin: 0;
}

.main h2::before {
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

.manage-link {
  font-size: 0.875rem;
  color: var(--brand-primary);
  text-decoration: none;
}

.manage-link:hover {
  text-decoration: underline;
}

.message-form {
  background: #fff;
  border-radius: var(--radius-md);
  padding: 1.5rem;
  margin-bottom: 2rem;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
}

.message-form .el-button {
  margin-top: 1rem;
}

.login-tip {
  text-align: center;
  padding: 1rem;
  background: var(--el-color-primary-light-9);
  border-radius: var(--radius-sm);
  margin-bottom: 2rem;
}

.login-tip a {
  color: var(--brand-primary);
  text-decoration: none;
}

.empty-tip {
  text-align: center;
  padding: 3rem 2rem;
  color: var(--ink-400);
  background: var(--bg-card);
  border-radius: var(--radius-md);
  border: 1px solid var(--line);
}

.message-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.message-item {
  background: #fff;
  border-radius: var(--radius-md);
  padding: 1.5rem;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
}

.message-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.message-author {
  font-weight: 600;
  color: var(--ink-900);
}

.message-date {
  color: #666;
  font-size: 0.875rem;
}

.message-content {
  color: #333;
  line-height: 1.6;
}

.message-status {
  font-size: 0.75rem;
  padding: 0.125rem 0.5rem;
  border-radius: 4px;
  margin-left: 0.5rem;
}

.message-status.pending {
  background: #E6A23C;
  color: #fff;
}

.message-status.rejected {
  background: #F56C6C;
  color: #fff;
}

.message-actions {
  margin-top: 0.75rem;
  display: flex;
  gap: 0.5rem;
}
</style>
