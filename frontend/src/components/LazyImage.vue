<template>
  <div ref="container" class="lazy-image" :class="{ 'is-loaded': isLoaded, 'has-error': hasError }">
    <img
      v-if="shouldLoad && !hasError"
      :src="src"
      :alt="alt"
      :loading="eager ? 'eager' : 'lazy'"
      :fetchpriority="eager ? 'high' : 'low'"
      decoding="async"
      @load="isLoaded = true"
      @error="hasError = true"
    />
    <span v-if="hasError" class="fallback" role="img" :aria-label="alt">图片加载失败</span>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps({
  src: { type: String, required: true },
  alt: { type: String, default: '' },
  eager: { type: Boolean, default: false }
})

const container = ref(null)
const shouldLoad = ref(props.eager)
const isLoaded = ref(false)
const hasError = ref(false)
let observer

onMounted(() => {
  if (props.eager || !('IntersectionObserver' in window)) {
    shouldLoad.value = true
    return
  }

  observer = new IntersectionObserver(
    ([entry]) => {
      if (entry.isIntersecting) {
        shouldLoad.value = true
        observer.disconnect()
      }
    },
    { rootMargin: '300px 0px' }
  )
  observer.observe(container.value)
})

onBeforeUnmount(() => observer?.disconnect())
</script>

<style scoped>
.lazy-image {
  position: relative;
  aspect-ratio: 16 / 9;
  overflow: hidden;
  background: linear-gradient(110deg, #f1f3f5 8%, #e9ecef 18%, #f1f3f5 33%);
  background-size: 200% 100%;
  animation: shimmer 1.4s linear infinite;
}

.lazy-image.is-loaded,
.lazy-image.has-error {
  animation: none;
  background: #f1f3f5;
}

img,
.fallback {
  display: block;
  width: 100%;
  height: 100%;
}

img {
  object-fit: cover;
  opacity: 0;
  transition: opacity 180ms ease-out;
}

.is-loaded img {
  opacity: 1;
}

.fallback {
  display: grid;
  place-items: center;
  color: #909399;
  font-size: 0.875rem;
}

@keyframes shimmer {
  to {
    background-position: -200% 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .lazy-image {
    animation: none;
  }
}
</style>
