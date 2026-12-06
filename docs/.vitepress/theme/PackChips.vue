<script setup>
import { onMounted, ref } from 'vue'
import { latest } from './useLatest'

const packs = [
  {
    key: 'Ads',
    name: '广告拦截',
    desc: '主列表。横幅、开屏、贴片，元素隐藏和手写例外都在里面，ADgk 与 AWAvenue 秋风已在其中。',
    meta: '303,588 行 · 10.86 MB'
  },
  {
    key: 'Privacy',
    name: '隐私追踪',
    desc: '基于 EasyPrivacy。统计埋点、跨站追踪脚本。',
    meta: '56,945 行 · 1.43 MB'
  },
  {
    key: 'Phishing',
    name: '钓鱼站点',
    desc: '基于 malware-filter。仿冒登录页、诈骗域名。',
    meta: '40,200 行 · 1.84 MB'
  },
  {
    key: 'Annoyance',
    name: '页面骚扰元素',
    desc: 'Cookie 横幅、订阅弹窗、社交按钮。以元素隐藏规则为主。',
    meta: '66,987 行 · 2.72 MB'
  },
  {
    key: 'DNS',
    name: 'DNS 加强',
    desc: '域名层合并，36 万条纯域名。面向 AdGuard Home / DNS。',
    meta: '365,697 行 · 8.24 MB'
  },
  {
    key: 'exports',
    name: '跨格式导出',
    desc: '域名层另出 DNS / HOSTS 两种格式，Clash / Surge / Quantumult X 的 rule-set 也在同一批导出里。',
    meta: '5 份 · 64.9 MB',
    href: '../guide/clients'
  }
]

const files = ref(null)
const exports = ref(null)
const version = ref('')
onMounted(async () => {
  const d = await latest()
  if (d) {
    if (d.files) files.value = d.files
    if (d.exports) exports.value = d.exports
    version.value = d.version || ''
  }
})

function size(p) {
  if (p.key === 'exports') {
    const e = exports.value
    if (!e) return p.meta
    const n = Object.keys(e).length
    const total = Object.values(e).reduce((a, v) => a + (v.mb || 0), 0)
    return n + ' 份 · ' + total.toFixed(1) + ' MB'
  }
  const f = files.value && files.value[p.key]
  if (!f) return p.meta
  return f.lines.toLocaleString('en-US') + ' 行 · ' + f.mb + ' MB'
}
function live(p) {
  return p.key === 'exports' ? !!exports.value : !!(files.value && files.value[p.key])
}
</script>

<template>
  <div class="pc">
    <div class="pc-grid">
      <component
        :is="p.href ? 'a' : 'div'"
        v-for="p in packs"
        :key="p.key"
        class="pc-chip"
        :href="p.href"
      >
        <div class="pc-head">
          <span class="pc-name">{{ p.name }}</span>
          <span v-if="p.href" class="pc-more">→</span>
        </div>
        <p class="pc-desc">{{ p.desc }}</p>
        <div class="pc-meta">
          <span class="pc-dot" :class="{ on: live(p) }"></span>
          {{ size(p) }}
        </div>
      </component>
    </div>
    <p class="pc-note">
      <span v-if="files">
        行数与体积实时读自 latest.json（CI 每次构建更新）<template v-if="version">，当前版本 {{ version }}</template>。
      </span>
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
  display: block;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  padding: 13px 15px;
  transition: border-color 0.18s, transform 0.18s;
}
.pc-chip:hover {
  transform: translateY(-2px);
  border-color: var(--vp-c-brand-1);
  text-decoration: none;
}
.pc-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.pc-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.pc-more {
  color: var(--vp-c-brand-1);
  font-size: 13px;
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
