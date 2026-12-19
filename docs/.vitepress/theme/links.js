import { ref } from 'vue'
import { latestSnapshot } from './useLatest'

/* 地址与列表元数据只在这里写一遍，安装页、列表页、首页都从这里取。
   规模在构建时从 latest.json 内联，静态值只做兜底。 */
const RAW = 'https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/'

export const ITEMS = {
  Ads: {
    name: '广告',
    label: 'FusionBlock Ads',
    url: RAW + 'FusionBlock-Ads.txt',
    key: 'Ads',
    tag: '必装',
    role: '广告拦截主列表',
    best: '全平台',
    note: '横幅、开屏、视频贴片，手写例外和登录保护都在这一份里。'
  },
  Privacy: {
    name: '隐私',
    label: 'FusionBlock Privacy',
    url: RAW + 'FusionBlock-Privacy.txt',
    key: 'Privacy',
    tag: '建议',
    role: '隐私与追踪',
    best: '跨站追踪明显',
    note: '统计埋点、跨站追踪脚本，基于 EasyPrivacy。'
  },
  Phishing: {
    name: '钓鱼',
    label: 'FusionBlock Phishing',
    url: RAW + 'FusionBlock-Phishing.txt',
    key: 'Phishing',
    tag: '建议',
    role: '钓鱼与仿冒',
    best: '有仿冒风险',
    note: '仿冒登录页、诈骗域名，基于 malware-filter。'
  },
  Annoyance: {
    name: '骚扰',
    label: 'FusionBlock Annoyance',
    url: RAW + 'FusionBlock-Annoyance.txt',
    key: 'Annoyance',
    tag: '可选',
    role: '页面骚扰元素',
    best: '桌面端为主',
    note: 'Cookie 横幅、订阅弹窗、社交按钮。移动端收益小一些。'
  }
}

/* Lite：每份 Normal 列表各配一份对应的精简版。同一份的 Normal 与 Lite 二选一、
   不叠加——Normal 已经包含它的 Lite 的全部内容，混装只是同一个域拦两遍。
   安装页上 Normal 四张卡和 Lite 四张卡中间隔开一段空白。 */
export const LITE = {
  Ads: {
    name: '广告 Lite',
    label: 'FusionBlock Ads Lite',
    url: RAW + 'FusionBlock-Ads-Lite.txt',
    key: 'Ads-Lite',
    tag: '低配',
    note: '只剩域名层。只收三份以上上游同时拦的域，或域名整段命中广告词的域。'
  },
  Privacy: {
    name: '隐私 Lite',
    label: 'FusionBlock Privacy Lite',
    url: RAW + 'FusionBlock-Privacy-Lite.txt',
    key: 'Privacy-Lite',
    tag: '低配',
    note: '只剩域名层，路径规则不出。'
  },
  Phishing: {
    name: '钓鱼 Lite',
    label: 'FusionBlock Phishing Lite',
    url: RAW + 'FusionBlock-Phishing-Lite.txt',
    key: 'Phishing-Lite',
    tag: '低配',
    note: '只剩域名层，路径级规则去掉。'
  },
  Annoyance: {
    name: '骚扰 Lite',
    label: 'FusionBlock Annoyance Lite',
    url: RAW + 'FusionBlock-Annoyance-Lite.txt',
    key: 'Annoyance-Lite',
    tag: '低配',
    note: '域名层照留，元素隐藏只留不带域名的通用规则。'
  }
}

export const ADBLOCK = ['Ads', 'Privacy', 'Phishing', 'Annoyance']

/* 配套用户脚本，装法跟过滤器不同：没有 adguard: 协议，只能复制地址去客户端扩展页添加 */
export const SCRIPT = {
  name: '增强',
  tag: '可选',
  meta: '用户脚本',
  url: 'https://liu134921.github.io/FusionBlock/enhance.user.js',
  /* github.io 在有些网络下打不开，这份走订阅同一条代理 */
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
