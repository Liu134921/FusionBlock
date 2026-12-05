<script setup>
import { computed, onMounted, ref } from 'vue'
import { latest } from './useLatest'

const props = defineProps({
  title: { type: String, required: true },
  pill: { type: String, default: '' },
  // ok=建议开 warn=必加 mute=可选
  tone: { type: String, default: 'ok' },
  desc: { type: String, default: '' },
  // 静态兜底值；页面加载到 latest.json 后会被真实数字顶掉
  meta: { type: String, default: '' },
  url: { type: String, required: true },
  // abp:subscribe 的 title 参数
  name: { type: String, default: '' }
})

const isMobile = ref(false)
const copied = ref(false)
let timer = null

// 从订阅地址里认出包名（FusionBlock-Ads.txt -> Ads），去 latest.json 查真实规模
const pkg = computed(() => (props.url.match(/FusionBlock-(.+)\.txt/) || [])[1] || '')
const liveMeta = ref('')
onMounted(async () => {
  const d = await latest()
  const f = d && d.files && d.files[pkg.value]
  if (f) {
    liveMeta.value = f.lines.toLocaleString('en-US') + ' 行 · ' + f.mb + ' MB'
  }
})
const metaText = computed(() => liveMeta.value || props.meta)

const abpUrl = computed(
  () =>
    `abp:subscribe?location=${encodeURIComponent(props.url)}&title=${encodeURIComponent(props.name || props.title)}`
)

onMounted(() => {
  try {
    const ua = navigator.userAgent || ''
    const touch = (navigator.maxTouchPoints || 0) > 0
    const re = /Android|iPhone|iPod|Mobile|HarmonyOS|Windows Phone|BlackBerry|Opera Mini/i
    const ipad =
      /iPad/i.test(ua) || (/Macintosh/i.test(ua) && touch && window.innerWidth <= 1024)
    isMobile.value = re.test(ua) || ipad
  } catch (e) {
    /* 识别失败保持桌面默认 */
  }
})

async function copy() {
  const text = props.url
  let ok = false
  if (navigator.clipboard && window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(text)
      ok = true
    } catch (e) {
      /* 走降级 */
    }
  }
  if (!ok) {
    const ta = document.createElement('textarea')
    ta.value = text
    ta.style.position = 'fixed'
    ta.style.top = '-1000px'
    ta.setAttribute('readonly', '')
    document.body.appendChild(ta)
    ta.select()
    try {
      document.execCommand('copy')
      ok = true
    } catch (e) {
      /* 放弃 */
    }
    document.body.removeChild(ta)
  }
  if (ok) {
    copied.value = true
    clearTimeout(timer)
    timer = setTimeout(() => {
      copied.value = false
    }, 1500)
  }
}
</script>

<template>
  <div class="sub-card" :class="{ hot: tone === 'warn' }">
    <div class="sub-head">
      <h3 class="sub-title">{{ title }}</h3>
      <span v-if="pill" class="pill" :class="tone">{{ pill }}</span>
    </div>
    <p v-if="desc" class="sub-desc">{{ desc }}</p>
    <p v-if="metaText" class="sub-meta">{{ metaText }}</p>
    <div class="sub-url">{{ url }}</div>
    <div class="sub-acts">
      <a v-if="isMobile" class="sub-btn solid" :href="abpUrl">一键添加</a>
      <button
        class="sub-btn ghost"
        :class="{ done: copied }"
        type="button"
        @click="copy"
      >
        {{ copied ? '已复制' : '复制链接' }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.sub-card {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  padding: 18px 20px;
  margin: 14px 0;
  transition: border-color 0.18s;
}
.sub-card:hover {
  border-color: var(--vp-c-brand-1);
}
.sub-card.hot {
  border-left: 3px solid var(--vp-c-brand-1);
}
.sub-head {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.sub-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: var(--vp-c-text-1);
  border-top: none;
}
.pill {
  font-size: 11px;
  line-height: 1;
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
}
.pill.mute {
  border-color: var(--vp-c-divider);
  color: var(--vp-c-text-3);
  background: transparent;
}
.pill.warn {
  border-color: rgba(223, 142, 29, 0.4);
  color: #df8e1d;
  background: rgba(223, 142, 29, 0.08);
}
.dark .pill.warn {
  border-color: rgba(249, 226, 175, 0.4);
  color: #f9e2af;
  background: rgba(249, 226, 175, 0.08);
}
.sub-desc {
  margin: 8px 0 0;
  font-size: 14px;
  color: var(--vp-c-text-2);
}
.sub-meta {
  margin: 10px 0 0;
  font-family: var(--vp-font-family-mono);
  font-size: 11.5px;
  color: var(--vp-c-text-3);
}
.sub-url {
  font-family: var(--vp-font-family-mono);
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--vp-c-text-2);
  background: var(--vp-c-bg);
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  padding: 10px 12px;
  margin: 12px 0;
  word-break: break-all;
}
.sub-acts {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.sub-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 38px;
  padding: 0 14px;
  border-radius: 6px;
  border: 1px solid transparent;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: filter 0.15s, border-color 0.15s, color 0.15s;
}
.sub-btn.solid {
  background: var(--vp-c-brand-1);
  color: #1e1e2e;
}
.sub-btn.solid:hover {
  filter: brightness(1.08);
}
.sub-btn.ghost {
  background: transparent;
  border-color: var(--vp-c-divider);
  color: var(--vp-c-text-1);
}
.sub-btn.ghost:hover {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.sub-btn.done {
  background: var(--vp-c-brand-soft);
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
</style>
