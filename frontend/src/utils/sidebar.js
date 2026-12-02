import axios_instance from '@/api/axios_instance'

let cachedSidebarData = null
let cacheTimestamp = 0
const CACHE_TTL = 5 * 60 * 1000 // 5 minutes

export async function fetchSidebarData() {
  const now = Date.now()
  if (cachedSidebarData && (now - cacheTimestamp) < CACHE_TTL) {
    return cachedSidebarData
  }
  const [catRes, tagRes] = await Promise.all([
    axios_instance.get('/categories/'),
    axios_instance.get('/tags/'),
  ])
  cachedSidebarData = {
    categories: catRes.data.results || catRes.data,
    tags: tagRes.data.results || tagRes.data,
  }
  cacheTimestamp = now
  return cachedSidebarData
}

export function invalidateSidebarCache() {
  cachedSidebarData = null
  cacheTimestamp = 0
}
