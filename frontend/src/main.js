import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import 'element-plus/theme-chalk/dark/css-vars.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import router from './router'
import * as Sentry from "@sentry/vue";
import { initTheme } from './utils/theme'

// 首帧前应用暗色主题，避免闪白屏
initTheme()


const app = createApp(App)
const pinia = createPinia()

// 仅在配置了真实 DSN 时启用 Sentry，避免 placeholder DSN 产生无效上报和告警
const sentryDsn = import.meta.env.VITE_SENTRY_DSN
if (sentryDsn && !/placeholder|example/i.test(sentryDsn)) {
  Sentry.init({
    app,
    dsn: sentryDsn,
    integrations: [
      Sentry.browserTracingIntegration({ router }),
    ],
    tracesSampleRate: 1.0,
    environment: import.meta.env.VITE_APP_ENV || 'development',
  });
}

for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(pinia)
app.use(router)
app.use(ElementPlus)

app.mount('#app')
