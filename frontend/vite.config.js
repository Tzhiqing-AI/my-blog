import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      },
      '/admin': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        bypass(req) {
          // 浏览器整页导航/刷新（Accept: text/html）回退到 SPA，
          // 由 Vue Router 接管；XHR/fetch 请求仍正常代理到 Django
          if (req.headers.accept && req.headers.accept.includes('text/html')) {
            return '/index.html'
          }
        }
      },
      '/media': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      },
      // 社交登录（allauth）的发起/回调必须整页到 Django，不能回退 SPA
      '/oauth': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      }
    }
  }
})
