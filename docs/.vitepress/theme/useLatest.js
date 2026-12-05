// latest.json 的共享加载器（构建摘要：各包行数 / MB / 体检计数）。
// 站点上所有需要"最新规模"的组件都用它，一次构建只 fetch 一份；
// 拉不到时各组件自己显示静态兜底值，页面不挂。
let cached = null

export function latest() {
  if (!cached) {
    cached = fetch('/FusionBlock/latest.json', { cache: 'no-cache' })
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null)
  }
  return cached
}
