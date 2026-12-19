import { ref } from 'vue'
import snapshot from '../../../mirrors.json'

/* 服务器在 GitHub 机房，它测出来的快不等于你这里快——raw.githubusercontent 在机房永远第一，
   在国内大概率连不上。所以 mirrors.json 只做初筛：能连通、拿到的是本次构建、产物大小对得上。
   真正挑谁在浏览器里再测一遍，按你的网络算。 */
const OK = (snapshot.mirrors || []).filter(
  m => m.ok && m.fresh && m.size_ok !== false && m.name !== 'raw'
)
const FALLBACK = {
  name: 'gh-proxy.org',
  base: 'https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/{f}'
}

export const checkedAt = snapshot.checked_at
export const candidates = OK.length ? OK.map(m => ({ name: m.name, base: m.base })) : [FALLBACK]
export const current = ref(candidates[0])
export const testing = ref(false)

function fill(base, file) {
  return base
    .replace('{repo}', 'Liu134921/FusionBlock')
    .replace('{branch}', 'main')
    .replace('{f}', file)
}

export function mirrorUrl(file) {
  return fill(current.value.base, file)
}

/* no-cors 只拿得到「通不通、多久」，拿不到内容对不对；内容对不对在 CI 那轮已经用大小比对验过了。
   8 个请求同时发会互相抢带宽，但每个只有 1KB 左右，比串行快得多。 */
function probe(base, timeout = 2500) {
  return new Promise(resolve => {
    const ctl = new AbortController()
    const timer = setTimeout(() => {
      ctl.abort()
      resolve(null)
    }, timeout)
    const t0 = performance.now()
    fetch(fill(base, 'latest.json'), { mode: 'no-cors', cache: 'no-store', signal: ctl.signal })
      .then(() => {
        clearTimeout(timer)
        resolve(Math.round(performance.now() - t0))
      })
      .catch(() => {
        clearTimeout(timer)
        resolve(null)
      })
  })
}

export async function pick() {
  if (testing.value) return
  testing.value = true
  try {
    const res = await Promise.all(candidates.map(async m => ({ m, ms: await probe(m.base) })))
    const live = res.filter(r => r.ms !== null).sort((a, b) => a.ms - b.ms)
    if (live.length) current.value = { ...live[0].m, ms: live[0].ms }
  } finally {
    testing.value = false
  }
}
