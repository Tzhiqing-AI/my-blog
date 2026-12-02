<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup>
</script>

<style>
/* ========== 品牌设计变量 ========== */
:root {
  /* 品牌主色：电光紫 */
  --brand-primary: #6c5ce7;
  --brand-primary-hover: #7f70ec;
  --brand-primary-active: #5a4bd1;
  --brand-accent: #a55eea;
  --brand-gradient: linear-gradient(135deg, #6c5ce7 0%, #a55eea 100%);
  --brand-gradient-soft: linear-gradient(135deg, rgba(108, 92, 231, 0.1) 0%, rgba(165, 94, 234, 0.1) 100%);

  /* 中性色阶 */
  --ink-900: #1f2233;
  --ink-700: #4b4f63;
  --ink-500: #6f7388;
  --ink-400: #8a8fa3;
  --ink-300: #b4b8c7;
  --line: #e8e9f0;
  --bg-page: #f6f7fb;
  --bg-card: #ffffff;

  /* 阴影 */
  --shadow-sm: 0 1px 3px rgba(31, 34, 51, 0.06);
  --shadow-md: 0 4px 16px rgba(31, 34, 51, 0.08);
  --shadow-lg: 0 12px 32px rgba(108, 92, 231, 0.14);

  /* 圆角 */
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
}

/* ========== Element Plus 主题覆盖 ========== */
:root {
  --el-color-primary: #6c5ce7;
  --el-color-primary-light-3: #9488f0;
  --el-color-primary-light-5: #b0a7f4;
  --el-color-primary-light-7: #ccc7f8;
  --el-color-primary-light-8: #ddd9fb;
  --el-color-primary-light-9: #efedfe;
  --el-color-primary-dark-2: #5a4bd1;

  --el-border-radius-base: 8px;
  --el-font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB',
    'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
}

/* ========== 暗色主题（html.dark 时启用；Element Plus 的 --el-* 由其在 main.js 导入的 dark css-vars 接管） ========== */
html.dark {
  /* 中性色阶反相 */
  --ink-900: #f2f3f8;
  --ink-700: #d5d8e6;
  --ink-500: #a7abc0;
  --ink-400: #8a8fa3;
  --ink-300: #5c6072;
  --line: #2c2f3d;
  --bg-page: #0f1016;
  --bg-card: #171925;

  /* 阴影加深 */
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.5);
  --shadow-md: 0 4px 16px rgba(0, 0, 0, 0.55);
  --shadow-lg: 0 12px 32px rgba(0, 0, 0, 0.65);

  /* 品牌渐变柔化，避免暗底上刺眼 */
  --brand-gradient-soft: linear-gradient(135deg, rgba(108, 92, 231, 0.18) 0%, rgba(165, 94, 234, 0.18) 100%);
}

html.dark body {
  background-color: var(--bg-page);
  color: var(--ink-700);
}

/* 搜索词高亮 <mark>（默认 mark 是黄底，暗色下太亮） */
mark {
  background-color: color-mix(in srgb, var(--brand-primary) 30%, transparent);
  color: inherit;
  border-radius: 2px;
  padding: 0 1px;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
}

body {
  font-family: var(--el-font-family);
  line-height: 1.6;
  color: var(--ink-700);
  background-color: var(--bg-page);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* ========== 通用动效关键帧 ========== */
@keyframes fade-up {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fade-in {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

/* 路由切换过渡 */
.fade-slide-enter-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(12px);
}
</style>
