<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header>
        <h2>登录</h2>
      </template>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleLogin" :loading="loading" style="width: 100%">
            登录
          </el-button>
        </el-form-item>
        <el-divider v-if="providers.length">或</el-divider>
        <el-button
          v-for="p in providers"
          :key="p"
          @click="startOAuth(p)"
          style="width: 100%; margin-bottom: 8px"
        >{{ oauthLabels[p] || p }} 登录</el-button>
      </el-form>
      <div class="footer">
        <span>还没有账号？</span>
        <router-link to="/register">立即注册</router-link>
      </div>
      <div class="back-home">
        <router-link to="/">← 返回首页</router-link>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'
import axios_instance from '@/api/axios_instance'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const formRef = ref(null)
const loading = ref(false)
const providers = ref([])
const oauthLabels = { github: 'GitHub', google: 'Google', weibo: '微博', weixin: '微信' }

// 第三方登录：整页跳到后端 allauth 发起端点；完成后经 oauth-exchange 带着 JWT 回 /login#access=...
const startOAuth = (provider) => {
  window.location.href = `/oauth/${provider}/login/`
}

// allauth 回调后回跳：从 URL fragment 取 JWT 完成登录
const handleOAuthReturn = async () => {
  const hash = window.location.hash.slice(1)
  if (!hash || !hash.includes('access=')) return
  const params = new URLSearchParams(hash)
  const access = params.get('access')
  const refresh = params.get('refresh')
  if (!access) return
  window.history.replaceState(null, '', window.location.pathname)
  authStore.setTokens(access, refresh)
  await authStore.fetchUserProfile()
  ElMessage.success('登录成功')
  router.push(route.query.redirect || '/')
}

onMounted(async () => {
  await handleOAuthReturn()
  if (route.query.oauth === 'failed') {
    ElMessage.error('第三方登录未完成，请重试')
  }
  try {
    const res = await axios_instance.get('/auth/oauth/providers/')
    providers.value = res.data.providers || []
  } catch {
    providers.value = []
  }
})

const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  const result = await authStore.login(form.username, form.password)
  loading.value = false

  if (result.success) {
    ElMessage.success('登录成功')
    const redirect = router.currentRoute.value.query.redirect || '/'
    router.push(redirect)
  } else {
    ElMessage.error(result.error)
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #6c5ce7 0%, #a55eea 100%);
}

.login-card {
  width: 400px;
  border-radius: var(--radius-md);
}

.login-card h2 {
  text-align: center;
  margin: 0;
}

.footer {
  text-align: center;
  margin-top: 16px;
}

.footer a {
  color: var(--brand-primary);
  text-decoration: none;
}

.footer a:hover {
  text-decoration: underline;
}

.back-home {
  text-align: center;
  margin-top: 10px;
}

.back-home a {
  color: var(--ink-400);
  text-decoration: none;
  font-size: 0.875rem;
}

.back-home a:hover {
  color: var(--brand-primary);
}
</style>
