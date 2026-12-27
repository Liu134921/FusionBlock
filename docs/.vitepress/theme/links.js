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
    tag: '必装',
    role: '广告拦截主列表',
    best: '全平台',
    note: '横幅、开屏、贴片、追踪域。'
  },
  Privacy: {
    name: '隐私',
    label: 'FusionBlock Privacy Neon',
    url: RAW + 'FusionBlock-Privacy-Neon.txt',
    key: 'Privacy-Neon',
    tag: '建议',
    role: '隐私与追踪',
    best: '跨站追踪明显',
    note: '跨站追踪和统计上报。'
  },
  Phishing: {
    name: '钓鱼',
    label: 'FusionBlock Phishing Neon',
    url: RAW + 'FusionBlock-Phishing-Neon.txt',
    key: 'Phishing-Neon',
    tag: '建议',
    role: '钓鱼与仿冒',
    best: '有仿冒风险',
    note: '钓鱼、仿冒和诈骗站点。'
  },
  Annoyance: {
    name: '骚扰',
    label: 'FusionBlock Annoyance Neon',
    url: RAW + 'FusionBlock-Annoyance-Neon.txt',
    key: 'Annoyance-Neon',
    tag: '可选',
    role: '页面骚扰元素',
    best: '桌面端为主',
    note: 'Cookie 横幅、弹窗、社交按钮。'
  }
}

/* Helium：每份 Neon 列表各配一份对应的轻量版。同一份的 Neon 与 Helium 二选一、
   不叠加——Neon 已经包含它的 Helium 的全部内容，混装只是同一个域拦两遍。
   安装页上 Neon 四张卡和 Helium 四张卡中间隔开一段空白。 */
export const HELIUM = {
  Ads: {
    name: '广告 Helium',
    label: 'FusionBlock Ads Helium',
    url: RAW + 'FusionBlock-Ads-Helium.txt',
    key: 'Ads-Helium',
    tag: '轻量',
    note: '只留域名层，与广告 Neon 二选一。'
  },
  Privacy: {
    name: '隐私 Helium',
    label: 'FusionBlock Privacy Helium',
    url: RAW + 'FusionBlock-Privacy-Helium.txt',
    key: 'Privacy-Helium',
    tag: '轻量',
    note: '只留域名层，与隐私 Neon 二选一。'
  },
  Phishing: {
    name: '钓鱼 Helium',
    label: 'FusionBlock Phishing Helium',
    url: RAW + 'FusionBlock-Phishing-Helium.txt',
    key: 'Phishing-Helium',
    tag: '轻量',
    note: '只留域名层，与钓鱼 Neon 二选一。'
  },
  Annoyance: {
    name: '骚扰 Helium',
    label: 'FusionBlock Annoyance Helium',
    url: RAW + 'FusionBlock-Annoyance-Helium.txt',
    key: 'Annoyance-Helium',
    tag: '轻量',
    note: '留域名层和通用元素隐藏，与骚扰 Neon 二选一。'
  }
}

export const ADBLOCK = ['Ads', 'Privacy', 'Phishing', 'Annoyance']

/* 配套用户脚本，装法跟过滤器不同：没有 adguard: 协议，只能复制地址去客户端扩展页添加 */
export const SCRIPT = {
  name: '增强',
  tag: '可选',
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
    return f.rules.toLocaleString('en-US') + ' 条 · ' + f.mb + ' MB'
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
