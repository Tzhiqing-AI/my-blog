<template>
  <footer class="footer">
    <div class="container">
      <nav class="footer-nav">
        <router-link to="/">首页</router-link>
        <router-link to="/search">搜索</router-link>
        <router-link to="/guestbook">留言板</router-link>
        <router-link to="/login">登录</router-link>
        <router-link to="/register">注册</router-link>
      </nav>
      <p>&copy; {{ year }} {{ siteName }}. All rights reserved.</p>
    </div>
  </footer>
</template>

<script setup>
const siteName = import.meta.env.VITE_SITE_NAME || 'My Blog'
const year = new Date().getFullYear()
</script>

<style scoped>
.footer {
  background: #232038;
  color: #fff;
  text-align: center;
  padding: 2rem 0 1.5rem;
  margin-top: auto;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1rem;
}

.footer-nav {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0.5rem 1.75rem;
  margin-bottom: 1rem;
}

.footer-nav a {
  color: rgba(255, 255, 255, 0.75);
  text-decoration: none;
  font-size: 0.9rem;
  transition: color 0.25s ease;
}

.footer-nav a:hover {
  color: #b0a7f4;
}

.footer p {
  margin: 0;
  font-size: 0.85rem;
  color: rgba(255, 255, 255, 0.5);
}
</style>
