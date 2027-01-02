import { ref } from 'vue'
import { latestSnapshot } from './useLatest'

/* 地址与列表元数据只在这里写一遍，安装页、列表页、首页都从这里取。
   规模在构建时从 latest.json 内联，静态值只做兜底。 */
const RAW = 'https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/'

export const NEON = {
  Ads: {
    name: '广告',
    label: 'FusionBlock Ads Neon',
    url: RAW + 'FusionBlock-Ads-Neon.txt',
    key: 'Ads-Neon',
    role: '广告拦截主列表',
    best: '全平台',
  },
  Privacy: {
    name: '隐私',
    label: 'FusionBlock Privacy Neon',
    url: RAW + 'FusionBlock-Privacy-Neon.txt',
    key: 'Privacy-Neon',
    role: '隐私与追踪',
    best: '跨站追踪明显',
  },
  Phishing: {
    name: '钓鱼',
    label: 'FusionBlock Phishing Neon',
    url: RAW + 'FusionBlock-Phishing-Neon.txt',
    key: 'Phishing-Neon',
    role: '钓鱼与仿冒',
    best: '有仿冒风险',
  },
  Malware: {
    name: '恶意软件',
    label: 'FusionBlock Malware Neon',
    url: RAW + 'FusionBlock-Malware-Neon.txt',
    key: 'Malware-Neon',
    role: '恶意软件与风险下载',
    best: '下载站与破解站',
  },
  Annoyance: {
    name: '骚扰',
    label: 'FusionBlock Annoyance Neon',
    url: RAW + 'FusionBlock-Annoyance-Neon.txt',
    key: 'Annoyance-Neon',
    role: '页面骚扰元素',
    best: '桌面端为主',
  }
}

/* Helium：每份 Neon 列表各配一份对应的轻量版。同一份的 Neon 与 Helium 二选一、
   不叠加——Neon 已经包含它的 Helium 的全部内容，混装只是同一个域拦两遍。
   安装页上 Neon 五张卡和 Helium 五张卡中间隔开一段空白。 */
export const HELIUM = {
  Ads: {
    name: '广告 Helium',
    label: 'FusionBlock Ads Helium',
    url: RAW + 'FusionBlock-Ads-Helium.txt',
    key: 'Ads-Helium',
  },
  Privacy: {
    name: '隐私 Helium',
    label: 'FusionBlock Privacy Helium',
    url: RAW + 'FusionBlock-Privacy-Helium.txt',
    key: 'Privacy-Helium',
  },
  Phishing: {
    name: '钓鱼 Helium',
    label: 'FusionBlock Phishing Helium',
    url: RAW + 'FusionBlock-Phishing-Helium.txt',
    key: 'Phishing-Helium',
  },
  Malware: {
    name: '恶意软件 Helium',
    label: 'FusionBlock Malware Helium',
    url: RAW + 'FusionBlock-Malware-Helium.txt',
    key: 'Malware-Helium',
  },
  Annoyance: {
    name: '骚扰 Helium',
    label: 'FusionBlock Annoyance Helium',
    url: RAW + 'FusionBlock-Annoyance-Helium.txt',
    key: 'Annoyance-Helium'
  }
}

export const ADBLOCK = ['Ads', 'Privacy', 'Phishing', 'Malware', 'Annoyance']

/* 配套用户脚本，兼容 AdGuard 内置脚本扩展、Via 浏览器和 Tampermonkey 等加载器 */
export const SCRIPT = {
  name: '脚本 Lithium',
  meta: '用户脚本',
  url: 'https://fusionblock.gravlens.zh.kg/enhance.user.js',
  /* 站点在有些网络下打不开，这份走订阅同一条代理 */
  proxy: 'https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/docs/public/enhance.user.js'
}

export function subscribeUrl(it) {
  return 'abp:subscribe?location=' + encodeURIComponent(it.url) +
    '&title=' + encodeURIComponent(it.label)
}

export function useLive() {
  const data = ref(latestSnapshot)
  function meta(it) {
    const d = data.value
    const f = d && it.key && d.files && d.files[it.key] ? d.files[it.key] : null
    if (!f) return ''
    return f.rules.toLocaleString('en-US') + ' 条目 · ' + f.mb + ' MB'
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
