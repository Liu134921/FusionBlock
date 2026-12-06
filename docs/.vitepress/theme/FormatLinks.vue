<script setup>
import { onMounted, ref } from 'vue'
import { withBase } from 'vitepress'
import { latest } from './useLatest'

/* 三种格式各一组，Adblock / DNS / HOSTS 直接展开，代理客户端的格式收在末尾的可展开分组里。
   地址固定，内容每八小时随构建更新；组内行数实时读 latest.json。 */
const RAW = 'https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/'
const REL = 'https://github.com/Liu134921/FusionBlock/releases/download/exports/'

const groups = [
  {
    id: 'adblock',
    name: 'AdGuard / Adblock 格式',
    line: '写成 ||域名^，带 ## 元素隐藏和 @@ 例外。五份各管一段，覆盖面最全的一种。',
    rows: [
      {
        label: 'FusionBlock Ads',
        note: '主列表：横幅、开屏、贴片，手写例外在里面',
        url: RAW + 'FusionBlock-Ads.txt',
        key: 'Ads',
        fallback: '303,621 行 · 10.86 MB'
      },
      {
        label: 'FusionBlock Privacy',
        note: '统计埋点、跨站追踪脚本',
        url: RAW + 'FusionBlock-Privacy.txt',
        key: 'Privacy',
        fallback: '56,943 行 · 1.43 MB'
      },
      {
        label: 'FusionBlock Phishing',
        note: '仿冒登录页、诈骗域名',
        url: RAW + 'FusionBlock-Phishing.txt',
        key: 'Phishing',
        fallback: '40,200 行 · 1.84 MB'
      },
      {
        label: 'FusionBlock Annoyance',
        note: 'Cookie 横幅、订阅弹窗、社交按钮',
        url: RAW + 'FusionBlock-Annoyance.txt',
        key: 'Annoyance',
        fallback: '66,987 行 · 2.72 MB'
      },
      {
        label: 'FusionBlock DNS',
        note: '域名层加强，AdGuard Home / DNS 也吃这份',
        url: RAW + 'FusionBlock-DNS.txt',
        key: 'DNS',
        fallback: '365,824 行 · 8.24 MB'
      }
    ]
  },
  {
    id: 'dnsmasq',
    name: 'DNS 格式',
    line: 'address=/域名/# 一行一个域名，dnsmasq、OpenWrt、SmartDNS 直接读。内容取自 DNS 包的域名层。',
    rows: [
      {
        label: 'fusionblock-dnsmasq.conf',
        note: '路由器 / NAS 上的 dnsmasq、OpenWrt、SmartDNS',
        url: REL + 'fusionblock-dnsmasq.conf',
        exp: 'dnsmasq',
        fallback: '约 36 万条'
      }
    ]
  },
  {
    id: 'hosts',
    name: 'HOSTS 格式',
    line: '0.0.0.0 域名，AdAway、路由器插件、本地 hosts 拼接。同一批域名层的另一种写法。',
    rows: [
      {
        label: 'fusionblock-hosts',
        note: 'AdGuard for iOS 的 DNS filters 一栏也能直接加它',
        url: REL + 'fusionblock-hosts',
        exp: 'hosts',
        fallback: '约 36 万条 · 9.8 MB'
      }
    ]
  }
]

// 次要格式：默认收起，只在可展开菜单里出现
const extras = [
  {
    label: 'Clash / mihomo',
    note: 'rule-provider（yaml）',
    url: REL + 'fusionblock-clash.yaml',
    exp: 'clash',
    fallback: '约 36 万条 · 15.68 MB'
  },
  {
    label: 'Surge',
    note: 'rule-set',
    url: REL + 'fusionblock-surge.list',
    exp: 'surge',
    fallback: '约 36 万条 · 14.3 MB'
  },
  {
    label: 'Quantumult X',
    note: 'filter',
    url: REL + 'fusionblock-quantumultx.list',
    exp: 'qx',
    fallback: '约 36 万条 · 14.3 MB'
  }
]

const data = ref(null)
onMounted(async () => {
  const d = await latest()
  if (d) data.value = d
})

function meta(row) {
  const d = data.value
  const f =
    d && row.key && d.files && d.files[row.key]
      ? d.files[row.key]
      : d && row.exp && d.exports && d.exports[row.exp]
        ? d.exports[row.exp]
        : null
  if (!f) return row.fallback
  return f.lines.toLocaleString('en-US') + ' 行 · ' + f.mb + ' MB'
}

const more = ref(false)
const copied = ref('')
let timer = null

async function copy(text) {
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
    copied.value = text
    clearTimeout(timer)
    timer = setTimeout(() => {
      copied.value = ''
    }, 1500)
  }
}
</script>

<template>
  <div class="fl">
    <section v-for="g in groups" :key="g.id" class="fl-group">
      <div class="fl-head">
        <h3 class="fl-title">{{ g.name }}</h3>
        <p class="fl-line">{{ g.line }}</p>
      </div>
      <div class="fl-row" v-for="r in g.rows" :key="r.url">
        <div class="fl-info">
          <span class="fl-name">{{ r.label }}</span>
          <span class="fl-note">{{ r.note }}</span>
        </div>
        <div class="fl-url">{{ r.url }}</div>
        <div class="fl-side">
          <span class="fl-meta">{{ meta(r) }}</span>
          <button
            type="button"
            class="fl-copy"
            :class="{ done: copied === r.url }"
            @click="copy(r.url)"
          >
            {{ copied === r.url ? '已复制' : '复制链接' }}
          </button>
        </div>
      </div>
    </section>

    <section class="fl-group fl-fold">
      <button type="button" class="fl-toggle" :aria-expanded="more" @click="more = !more">
        <span class="fl-caret">{{ more ? '▾' : '▸' }}</span>
        <span class="fl-toggle-name">其它格式：Clash / mihomo、Surge、Quantumult X</span>
        <span class="fl-toggle-hint">同样是 DNS 包的域名层，点开展开地址</span>
      </button>
      <div v-show="more" class="fl-panel">
        <div class="fl-row" v-for="r in extras" :key="r.url">
          <div class="fl-info">
            <span class="fl-name">{{ r.label }}</span>
            <span class="fl-note">{{ r.note }}</span>
          </div>
          <div class="fl-url">{{ r.url }}</div>
          <div class="fl-side">
            <span class="fl-meta">{{ meta(r) }}</span>
            <button
              type="button"
              class="fl-copy"
              :class="{ done: copied === r.url }"
              @click="copy(r.url)"
            >
              {{ copied === r.url ? '已复制' : '复制链接' }}
            </button>
          </div>
        </div>
        <p class="fl-panel-foot">
          这些格式接法各不相同，见<a class="fl-link" :href="withBase('/guide/clients.html')">其它客户端</a>。
        </p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.fl {
  margin: 18px 0 6px;
}
.fl-group {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  margin-bottom: 14px;
  overflow: hidden;
}
.fl-head {
  padding: 14px 18px 12px;
  border-bottom: 1px solid var(--vp-c-divider);
}
.fl-title {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
  color: var(--vp-c-brand-1);
  border-top: none;
}
.fl-line {
  margin: 6px 0 0;
  font-size: 12.5px;
  line-height: 1.65;
  color: var(--vp-c-text-2);
}
.fl-row {
  display: grid;
  grid-template-columns: minmax(150px, 200px) 1fr auto;
  gap: 10px 14px;
  align-items: center;
  padding: 12px 18px;
}
.fl-row + .fl-row {
  border-top: 1px solid var(--vp-c-divider);
}
.fl-info {
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.fl-name {
  font-family: var(--vp-font-family-mono);
  font-size: 12.5px;
  font-weight: 600;
  color: var(--vp-c-text-1);
  word-break: break-all;
}
.fl-note {
  font-size: 11.5px;
  color: var(--vp-c-text-3);
}
.fl-url {
  font-family: var(--vp-font-family-mono);
  font-size: 11px;
  line-height: 1.6;
  color: var(--vp-c-text-2);
  word-break: break-all;
}
.fl-side {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 6px;
}
.fl-meta {
  font-family: var(--vp-font-family-mono);
  font-size: 11px;
  color: var(--vp-c-text-3);
  white-space: nowrap;
}
.fl-copy {
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  border-radius: 6px;
  min-height: 30px;
  padding: 0 12px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.fl-copy:hover {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.fl-copy.done {
  background: var(--vp-c-brand-soft);
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.fl-toggle {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  width: 100%;
  border: none;
  background: transparent;
  padding: 14px 18px;
  cursor: pointer;
  text-align: left;
}
.fl-caret {
  color: var(--vp-c-brand-1);
  font-size: 12px;
}
.fl-toggle-name {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.fl-toggle-hint {
  font-size: 11.5px;
  color: var(--vp-c-text-3);
}
.fl-toggle:hover .fl-toggle-name {
  color: var(--vp-c-brand-1);
}
.fl-panel {
  border-top: 1px solid var(--vp-c-divider);
}
.fl-panel .fl-row + .fl-row {
  border-top: 1px solid var(--vp-c-divider);
}
.fl-panel-foot {
  margin: 0;
  padding: 10px 18px 14px;
  font-size: 12.5px;
  color: var(--vp-c-text-3);
  border-top: 1px solid var(--vp-c-divider);
}
.fl-link {
  color: var(--vp-c-brand-1);
  text-decoration: none;
}
.fl-link:hover {
  text-decoration: underline;
}
@media (max-width: 768px) {
  .fl-row {
    grid-template-columns: 1fr;
  }
  .fl-side {
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
  }
}
</style>
