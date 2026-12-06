<script setup>
import { onMounted, ref } from 'vue'
import { latest } from './useLatest'

// tone: ok=建议开 mute=按需
const packs = [
  {
    key: 'Ads',
    name: '广告拦截',
    tone: 'ok',
    pill: '建议开',
    desc: '主列表。横幅、开屏、贴片，元素隐藏和手写例外都在里面。',
    meta: '292,865 行 · 10.6 MB'
  },
  {
    key: 'Privacy',
    name: '隐私追踪',
    tone: 'ok',
    pill: '建议开',
    desc: '基于 EasyPrivacy。统计埋点、跨站追踪脚本。',
    meta: '56,914 行 · 1.4 MB'
  },
  {
    key: 'Phishing',
    name: '钓鱼站点',
    tone: 'ok',
    pill: '建议开',
    desc: '基于 malware-filter。仿冒登录页、诈骗域名。',
    meta: '40,573 行 · 1.9 MB'
  },
  {
    key: 'Annoyance',
    name: '页面骚扰元素',
    tone: 'mute',
    pill: '可选',
    desc: 'Cookie 横幅、订阅弹窗、社交按钮。',
    meta: '67,002 行 · 2.7 MB'
  },
  {
    key: 'DNS',
    name: 'DNS 加强',
    tone: 'mute',
    pill: '仅 AdGuard Home',
    desc: '域名层合并。手机端别加，体积会拖慢加载。',
    meta: '365,554 行 · 8.2 MB'
  }
]

const files = ref(null)
onMounted(async () => {
  const d = await latest()
  if (d && d.files) files.value = d.files
})

function size(p) {
  const f = files.value && files.value[p.key]
  if (!f) return p.meta
  return f.lines.toLocaleString('en-US') + ' 行 · ' + f.mb + ' MB'
}
function live(p) {
  return !!(files.value && files.value[p.key])
}
</script>

<template>
  <div class="pc">
    <div class="pc-grid">
      <div v-for="p in packs" :key="p.key" class="pc-chip" :class="'t-' + p.tone">
        <div class="pc-head">
          <span class="pc-name">{{ p.name }}</span>
          <span class="pc-pill">{{ p.pill }}</span>
        </div>
        <p class="pc-desc">{{ p.desc }}</p>
        <div class="pc-meta">
          <span class="pc-dot" :class="{ on: live(p) }"></span>
          {{ size(p) }}
        </div>
      </div>
    </div>
    <p class="pc-note">
      <span v-if="files">行数与体积实时读自 latest.json（CI 每次构建更新）。</span>
      <span v-else>行数与体积为静态参考值，正在同步最新构建…</span>
    </p>
  </div>
</template>

<style scoped>
.pc-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
  gap: 10px;
  margin: 14px 0 8px;
}
.pc-chip {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  padding: 13px 15px;
  transition: border-color 0.18s, transform 0.18s;
}
.pc-chip:hover {
  transform: translateY(-2px);
  border-color: var(--vp-c-brand-1);
}
.pc-chip.t-ok:hover {
  border-color: var(--vp-c-brand-1);
}
.pc-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.pc-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.pc-pill {
  font-size: 11px;
  line-height: 1;
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
  white-space: nowrap;
}
.t-mute .pc-pill {
  border-color: var(--vp-c-divider);
  color: var(--vp-c-text-3);
  background: transparent;
}
.pc-desc {
  margin: 7px 0 0;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--vp-c-text-2);
}
.pc-meta {
  margin-top: 9px;
  display: flex;
  align-items: center;
  gap: 6px;
  font-family: var(--vp-font-family-mono);
  font-size: 11px;
  color: var(--vp-c-text-3);
}
.pc-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--vp-c-divider);
  flex: none;
  transition: background 0.3s;
}
.pc-dot.on {
  background: var(--vp-c-brand-1);
  box-shadow: 0 0 0 3px var(--vp-c-brand-soft);
}
.pc-note {
  margin: 6px 0 0;
  font-size: 11.5px;
  color: var(--vp-c-text-3);
}
</style>
