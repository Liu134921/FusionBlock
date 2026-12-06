<script setup>
import { ITEMS, useCopy, useLive } from './links'

/* 安装页各客户端共用：传入链接 id，只列地址，不放教程 */
defineProps({
  ids: { type: Array, required: true }
})
const { meta } = useLive()
const { copied, copy } = useCopy()
</script>

<template>
  <div class="ll">
    <div class="ll-row" v-for="id in ids" :key="id">
      <div class="ll-main">
        <span class="ll-name">{{ ITEMS[id].label }}</span>
        <span class="ll-url">{{ ITEMS[id].url }}</span>
      </div>
      <div class="ll-side">
        <span class="ll-meta">{{ meta(id) }}</span>
        <button
          type="button"
          class="ll-copy"
          :class="{ done: copied === ITEMS[id].url }"
          @click="copy(ITEMS[id].url)"
        >
          {{ copied === ITEMS[id].url ? '已复制' : '复制' }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.ll {
  margin: 14px 0;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  overflow: hidden;
}
.ll-row {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
}
.ll-row + .ll-row {
  border-top: 1px solid var(--vp-c-divider);
}
.ll-main {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.ll-name {
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.ll-url {
  font-family: var(--vp-font-family-mono);
  font-size: 10.5px;
  line-height: 1.55;
  color: var(--vp-c-text-3);
  word-break: break-all;
}
.ll-side {
  display: flex;
  align-items: center;
  gap: 10px;
}
.ll-meta {
  font-family: var(--vp-font-family-mono);
  font-size: 11px;
  color: var(--vp-c-text-3);
  white-space: nowrap;
}
.ll-copy {
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  border-radius: 6px;
  min-height: 28px;
  padding: 0 14px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.ll-copy:hover {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.ll-copy.done {
  background: var(--vp-c-brand-soft);
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
@media (max-width: 640px) {
  .ll-row {
    grid-template-columns: 1fr;
  }
  .ll-side {
    justify-content: space-between;
  }
}
</style>
