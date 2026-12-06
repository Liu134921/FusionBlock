<script setup>
import { onMounted, ref } from 'vue'
import { latest } from './useLatest'

/* 首页的计数条，学秋风官网：版本 + 五个包各多少行，全部读 latest.json */
const data = ref(null)
onMounted(async () => {
  const d = await latest()
  if (d) data.value = d
})

const NAMES = { Ads: '广告', Privacy: '隐私', Phishing: '钓鱼', Annoyance: '骚扰', DNS: 'DNS' }
</script>

<template>
  <div v-if="data" class="hs">
    <div class="hs-item">
      <span class="hs-k">构建版本</span>
      <span class="hs-v">{{ data.version }}</span>
    </div>
    <div v-for="(f, k) in data.files" :key="k" class="hs-item">
      <span class="hs-k">{{ NAMES[k] || k }}</span>
      <span class="hs-v">{{ f.lines.toLocaleString('en-US') }}<i> 行</i></span>
    </div>
  </div>
</template>

<style scoped>
.hs {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 10px 42px;
  margin: 8px 0 36px;
}
.hs-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}
.hs-k {
  font-size: 12px;
  color: var(--vp-c-text-3);
}
.hs-v {
  font-family: var(--vp-font-family-mono);
  font-size: 17px;
  font-weight: 700;
  color: var(--vp-c-brand-1);
}
.hs-v i {
  font-style: normal;
  font-size: 11px;
  font-weight: 400;
  color: var(--vp-c-text-3);
}
</style>
