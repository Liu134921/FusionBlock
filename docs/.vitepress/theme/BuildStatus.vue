<script setup>
import { computed } from 'vue'
import { withBase } from 'vitepress'
import { ref } from 'vue'
import { latestSnapshot } from './useLatest'

const props = defineProps({
  detailed: Boolean
})

const data = ref(latestSnapshot)

const NAMES = {
  'Ads-Neon': '广告 Neon', 'Privacy-Neon': '隐私 Neon',
  'Phishing-Neon': '钓鱼 Neon', 'Annoyance-Neon': '骚扰 Neon',
  'Ads-Helium': '广告 Helium', 'Privacy-Helium': '隐私 Helium',
  'Phishing-Helium': '钓鱼 Helium', 'Annoyance-Helium': '骚扰 Helium'
}
const check = computed(() => (data.value && data.value.check) || null)
</script>

<template>
  <div v-if="data" class="bs" :class="{ 'bs-detailed': detailed }">
    <div class="bs-head">
      <span class="bs-dot" aria-hidden="true"></span>
      <span class="bs-kicker">最新构建</span>
      <strong class="bs-version">{{ data.version }}</strong>
      <a v-if="!detailed" class="bs-link" :href="withBase('/about')">关于 →</a>
    </div>
    <div class="bs-files">
      <div v-for="(f, k) in data.files" :key="k" class="bs-file">
        <span class="bs-name">{{ NAMES[k] || k }}</span>
        <span class="bs-rules">{{ f.rules.toLocaleString('en-US') }}<i> 条目</i></span>
        <span class="bs-mb">{{ f.mb }} MB</span>
      </div>
    </div>
    <div v-if="detailed && check" class="bs-check">
      <div v-for="(c, k) in check" :key="k" class="bs-check-item">
        <span class="bs-check-name">{{ NAMES[k] || k }} 体检</span>
        <span class="bs-check-num severe">严重 {{ c.severe }}</span>
        <span class="bs-check-num">关注 {{ c.watch }}</span>
        <span class="bs-check-num">已知功能域 {{ c.known_func }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.bs {
  margin: 26px 0 8px;
  padding: 16px 18px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 14px;
  background: var(--vp-c-bg-soft);
}
.bs-head {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}
.bs-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--vp-c-brand-1);
  box-shadow: 0 0 0 4px var(--vp-c-brand-soft);
}
.bs-kicker {
  font-size: 11px;
  font-weight: 700;
  color: var(--vp-c-text-3);
  letter-spacing: 0.05em;
}
.bs-version {
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  color: var(--vp-c-text-1);
}
.bs-link {
  margin-left: auto;
  font-size: 11px;
  color: var(--vp-c-brand-1);
  text-decoration: none;
}
.bs-link:hover { text-decoration: underline; }
.bs-files {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
}
.bs-file {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 10px 12px;
  border-radius: 9px;
  background: var(--vp-c-bg);
}
.bs-name {
  font-size: 10.5px;
  color: var(--vp-c-text-3);
}
.bs-rules {
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  font-weight: 700;
  color: var(--vp-c-text-1);
}
.bs-rules i {
  font-style: normal;
  font-size: 9px;
  font-weight: 400;
  color: var(--vp-c-text-3);
}
.bs-mb {
  font-family: var(--vp-font-family-mono);
  font-size: 9.5px;
  color: var(--vp-c-text-3);
}
.bs-check {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}
.bs-check-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  border-radius: 8px;
  background: var(--vp-c-bg);
  font-size: 10.5px;
  color: var(--vp-c-text-3);
}
.bs-check-name { font-weight: 700; color: var(--vp-c-text-2); }
.bs-check-num.severe { color: var(--vp-c-brand-1); }
.bs-empty {
  font-size: 12px;
  color: var(--vp-c-text-3);
}
@media (max-width: 700px) {
  .bs-files { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
