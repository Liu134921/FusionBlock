import { onMounted, ref } from 'vue'
import { latest } from './useLatest'

/* 地址只在这里写一遍：安装页的标签页和「地址与格式」页都从这里取，
   免得两处抄漏一条。规模读 latest.json，静态值是兜底。 */
const RAW = 'https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/'
const REL = 'https://github.com/Liu134921/FusionBlock/releases/download/exports/'

export const ITEMS = {
  Ads: {
    label: 'FusionBlock Ads',
    url: RAW + 'FusionBlock-Ads.txt',
    key: 'Ads',
    fallback: '303,588 行 · 10.86 MB',
    note: '主列表：横幅、开屏、贴片，手写例外在里面'
  },
  Privacy: {
    label: 'FusionBlock Privacy',
    url: RAW + 'FusionBlock-Privacy.txt',
    key: 'Privacy',
    fallback: '56,945 行 · 1.43 MB',
    note: '统计埋点、跨站追踪脚本'
  },
  Phishing: {
    label: 'FusionBlock Phishing',
    url: RAW + 'FusionBlock-Phishing.txt',
    key: 'Phishing',
    fallback: '40,200 行 · 1.84 MB',
    note: '仿冒登录页、诈骗域名'
  },
  Annoyance: {
    label: 'FusionBlock Annoyance',
    url: RAW + 'FusionBlock-Annoyance.txt',
    key: 'Annoyance',
    fallback: '66,987 行 · 2.72 MB',
    note: 'Cookie 横幅、订阅弹窗、社交按钮'
  },
  DNS: {
    label: 'FusionBlock-DNS.txt',
    url: RAW + 'FusionBlock-DNS.txt',
    key: 'DNS',
    fallback: '365,697 行 · 8.24 MB',
    note: 'AdGuard 语法，给 AdGuard Home、iOS DNS filters、AdGuard DNS'
  },
  dnsmasq: {
    label: 'fusionblock-dnsmasq.conf',
    url: REL + 'fusionblock-dnsmasq.conf',
    exp: 'dnsmasq',
    fallback: '362,484 行 · 10.83 MB',
    note: 'address=/域名/#，给 dnsmasq、OpenWrt、SmartDNS'
  },
  hosts: {
    label: 'fusionblock-hosts',
    url: REL + 'fusionblock-hosts',
    exp: 'hosts',
    fallback: '362,484 行 · 9.8 MB',
    note: '0.0.0.0 域名，给 AdAway、路由器、本地 hosts'
  },
  clash: {
    label: 'fusionblock-clash.yaml',
    url: REL + 'fusionblock-clash.yaml',
    exp: 'clash',
    fallback: '362,485 行 · 15.67 MB',
    note: 'mihomo / Clash rule-provider'
  },
  surge: {
    label: 'fusionblock-surge.list',
    url: REL + 'fusionblock-surge.list',
    exp: 'surge',
    fallback: '362,485 行 · 14.29 MB',
    note: 'Surge rule-set'
  },
  qx: {
    label: 'fusionblock-quantumultx.list',
    url: REL + 'fusionblock-quantumultx.list',
    exp: 'qx',
    fallback: '362,485 行 · 14.29 MB',
    note: 'Quantumult X filter'
  }
}

export const ADBLOCK = ['Ads', 'Privacy', 'Phishing', 'Annoyance']
export const EXTRA_FORMATS = ['clash', 'surge', 'qx']

export function useLive() {
  const data = ref(null)
  onMounted(async () => {
    const d = await latest()
    if (d) data.value = d
  })
  function meta(id) {
    const it = ITEMS[id]
    const d = data.value
    const f =
      d && it.key && d.files && d.files[it.key]
        ? d.files[it.key]
        : d && it.exp && d.exports && d.exports[it.exp]
          ? d.exports[it.exp]
          : null
    if (!f) return it.fallback
    return f.lines.toLocaleString('en-US') + ' 行 · ' + f.mb + ' MB'
  }
  return { meta }
}

export function useCopy() {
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
  return { copied, copy }
}
