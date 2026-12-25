<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useData } from 'vitepress'

defineProps<{ variant: 'bar' | 'screen' }>()

const KEY = 'vitepress-theme-appearance'
const { isDark } = useData()

type Mode = 'auto' | 'light' | 'dark'

const modes: { id: Mode; label: string; title: string }[] = [
  { id: 'auto', label: '自动', title: '跟随系统' },
  { id: 'light', label: '亮色', title: '固定亮色' },
  { id: 'dark', label: '暗色', title: '固定暗色' }
]

const read = (): Mode => {
  const v = localStorage.getItem(KEY)
  return v === 'light' || v === 'dark' ? v : 'auto'
}

const mode = ref<Mode>('auto')
let themeMeta: HTMLMetaElement[] = []

const setMode = (next: Mode) => {
  if (mode.value === next) return
  const prev = localStorage.getItem(KEY)
  mode.value = next
  localStorage.setItem(KEY, next)
  // localStorage 在同页不会自动派发 storage 事件，手动派发让 VitePress 的 useStorage 收到
  window.dispatchEvent(
    new StorageEvent('storage', {
      key: KEY,
      oldValue: prev,
      newValue: next,
      storageArea: window.localStorage,
      url: location.href
    })
  )
}

const syncMode = () => { mode.value = read() }
const syncThemeColor = () => {
  const color = isDark.value ? '#1e1e2e' : '#eff1f5'
  for (const m of themeMeta) m.content = color
}

watch(isDark, syncThemeColor)

onMounted(() => {
  syncMode()
  window.addEventListener('storage', syncMode)
  themeMeta = Array.from(document.querySelectorAll('meta[name="theme-color"]'))
  syncThemeColor()
  // 折叠菜单里原来放两态开关的那一组也一起藏掉，避免留一条分隔线
  document.querySelectorAll('.VPNavBarExtra .group').forEach((el) => {
    if (el.querySelector('.item.appearance')) (el as HTMLElement).style.display = 'none'
  })
})

onBeforeUnmount(() => {
  window.removeEventListener('storage', syncMode)
})
</script>

<template>
  <div class="am" :class="`am-${variant}`">
    <span v-if="variant === 'screen'" class="am-label">主题</span>
    <div class="am-seg" role="group" aria-label="主题模式">
      <button
        v-for="m in modes"
        :key="m.id"
        type="button"
        :class="{ 'is-active': mode === m.id }"
        :aria-pressed="mode === m.id"
        :title="m.title"
        @click="setMode(m.id)"
      >
        {{ m.label }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.am-seg {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 2px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 10px;
  background: var(--vp-c-bg-soft);
}

.am-seg button {
  height: 24px;
  padding: 0 8px;
  border: 1px solid transparent;
  border-radius: 7px;
  background: transparent;
  color: var(--vp-c-text-3);
  font-family: inherit;
  font-size: 12px;
  font-weight: 500;
  line-height: 1;
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.15s, background 0.15s, border-color 0.15s;
}

.am-seg button:hover {
  color: var(--vp-c-text-1);
}

.am-seg button.is-active {
  border-color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
}

.am-bar {
  display: flex;
  align-items: center;
  margin-left: 8px;
}

.am-screen {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 16px;
  padding: 12px 14px 12px 16px;
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
}

.am-label {
  font-size: 12px;
  font-weight: 500;
  line-height: 24px;
  color: var(--vp-c-text-2);
}

.am-screen .am-seg button {
  height: 28px;
  padding: 0 10px;
}

@media (max-width: 767px) {
  .am-bar {
    display: none;
  }
}
</style>