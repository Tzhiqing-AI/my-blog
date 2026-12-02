// 暗色模式：localStorage 持久化，未手动选过则跟随系统
const STORAGE_KEY = 'theme'

export function getPreferredTheme() {
  const saved = localStorage.getItem(STORAGE_KEY)
  if (saved === 'dark' || saved === 'light') return saved
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

export function applyTheme(theme) {
  document.documentElement.classList.toggle('dark', theme === 'dark')
}

// 在 main.js 最早期调用，避免暗色用户首帧闪白屏
export function initTheme() {
  applyTheme(getPreferredTheme())
}

// 切换并持久化；传 'auto' 清除持久化、恢复跟随系统
export function toggleTheme() {
  const next = getPreferredTheme() === 'dark' ? 'light' : 'dark'
  localStorage.setItem(STORAGE_KEY, next)
  applyTheme(next)
  return next
}
