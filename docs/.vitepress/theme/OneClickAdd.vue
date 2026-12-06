<script setup>
import { onMounted, ref } from 'vue'

/* Windows 版开了「自动截取过滤器订阅 URL」时会接 abp:subscribe 链接，
   所以桌面也保留一键添加；同一份地址再给个复制按钮兜底（Mac / iOS 走按 URL 手动加）。 */
const RAW = 'https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main'
const PACKS = [
  { file: 'FusionBlock-Ads.txt', title: 'FusionBlock Ads', label: '主列表', solid: true },
  { file: 'FusionBlock-Privacy.txt', title: 'FusionBlock Privacy', label: '隐私追踪' },
  { file: 'FusionBlock-Phishing.txt', title: 'FusionBlock Phishing', label: '钓鱼站点' }
]

const isMobile = ref(false)
const checked = ref(false)
const copied = ref('')

const url = (p) => `${RAW}/${p.file}`
const abp = (p) =>
  `abp:subscribe?location=${encodeURIComponent(url(p))}&title=${encodeURIComponent(p.title)}`

function flash(key) {
  copied.value = key
  setTimeout(() => (copied.value = ''), 1800)
}

async function copyAll() {
  const text = PACKS.map(url).join('\n')
  try {
    await navigator.clipboard.writeText(text)
    flash('ok')
  } catch (e) {
    flash('fail')
  }
}

onMounted(() => {
  try {
    const ua = navigator.userAgent || ''
    const touch = (navigator.maxTouchPoints || 0) > 0
    const re = /Android|iPhone|iPod|Mobile|HarmonyOS|Windows Phone|BlackBerry|Opera Mini/i
    const ipad =
      /iPad/i.test(ua) || (/Macintosh/i.test(ua) && touch && window.innerWidth <= 1024)
    isMobile.value = re.test(ua) || ipad
  } catch (e) {
    /* 识别失败按桌面处理 */
  }
  checked.value = true
})
</script>

<template>
  <div class="oc">
    <div class="devline">
      <span class="dot"></span>
      <span v-if="!checked">正在识别设备…</span>
      <span v-else-if="isMobile">
        已识别为<b>移动设备</b> · 下面的按钮直接唤起 AdGuard</span
      >
      <span v-else>
        已识别为<b>桌面设备</b> · Windows 版和 AdGuard 扩展能直接接 abp: 链接，Mac 版用「复制三条地址」</span
      >
    </div>

    <div class="oc-card">
      <div class="oc-head">
        <h3 class="oc-title">{{ isMobile ? '手机上一键装' : '桌面版：先试一键，不行就复制' }}</h3>
        <span class="oc-pill">{{ isMobile ? '已识别移动端' : '已识别桌面端' }}</span>
      </div>
      <p class="oc-desc">
        按钮走的是 <code>abp:subscribe</code> 链接。Android 版和 AdGuard 扩展的更新日志里都写了会拦截
        <code>abp:subscribe</code>；Windows 版要先开着「设置 → 应用设置 → 高级设置 → 自动截取过滤器订阅
        URL」；Mac 版只写了「按 URL 添加」，点没反应就用右边那个按钮复制地址。手写例外已经在主列表里，前提是先装好
        AdGuard。
      </p>
      <div class="oc-acts">
        <a
          v-for="p in PACKS"
          :key="p.file"
          class="oc-btn"
          :class="p.solid ? 'solid' : 'ghost'"
          :href="abp(p)"
          >一键添加{{ p.label }}</a
        >
        <button type="button" class="oc-btn copy" @click="copyAll">
          {{ copied === 'fail' ? '复制失败，手动选' : copied === 'ok' ? '已复制三条地址' : '复制三条地址' }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.devline {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  padding: 9px 12px;
  margin: 4px 0 16px;
  border: 1px dashed var(--vp-c-divider);
  border-radius: 6px;
  font-size: 12px;
  font-family: var(--vp-font-family-mono);
  color: var(--vp-c-text-3);
}
.devline .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--vp-c-brand-1);
  flex: none;
  box-shadow: 0 0 0 3px var(--vp-c-brand-soft);
}
.devline b {
  color: var(--vp-c-brand-1);
  font-weight: 500;
}
.oc-card {
  border: 1px solid var(--vp-c-brand-1);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  padding: 18px 20px;
  margin-bottom: 16px;
}
.oc-head {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.oc-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--vp-c-text-1);
  border-top: none;
}
.oc-pill {
  font-size: 11px;
  line-height: 1;
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
}
.oc-desc {
  margin: 8px 0 14px;
  font-size: 14px;
  color: var(--vp-c-text-2);
}
.oc-acts {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.oc-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 42px;
  padding: 0 15px;
  border-radius: 6px;
  border: 1px solid transparent;
  font-size: 13px;
  font-weight: 600;
  transition: filter 0.15s, border-color 0.15s, color 0.15s;
}
.oc-btn.solid {
  background: var(--vp-c-brand-1);
  color: #1e1e2e;
}
.oc-btn.solid:hover {
  filter: brightness(1.08);
}
.oc-btn.ghost {
  background: transparent;
  border-color: var(--vp-c-divider);
  color: var(--vp-c-text-1);
}
.oc-btn.ghost:hover {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.oc-btn.copy {
  background: var(--vp-c-bg);
  border-color: var(--vp-c-divider);
  color: var(--vp-c-text-2);
  font-family: inherit;
  cursor: pointer;
}
.oc-btn.copy:hover {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
</style>
