---
layout: home

hero:
  name: FusionBlock
  text: 把广告拦干净，不误伤微信。
  tagline: 七份 AdGuard 过滤器，合并二十八份上游清单。去重、化简、把会误伤常用服务的规则单挑出来，再用四十二个关键域名过一遍体检。订阅之后，它每八小时自己重建。
  actions:
    - theme: brand
      text: 快速安装
      link: /guide/install
    - theme: alt
      text: 订阅地址
      link: /guide/feeds
    - theme: alt
      text: GitHub
      link: https://github.com/Liu134921/FusionBlock

features:
  - title: 7 份过滤器
    details: Ads / Privacy / Phishing / Whitelist 建议全开，Annoyance、DNS 可选加强，Extra-CN 不建议。
  - title: 28 个上游源
    details: 不手写规则，只做合并、去重、等价化简。上游本身出问题，去对应项目反馈。
  - title: 88.8 万行规则
    details: 全部由 CI 生成，手改会在下次构建被覆盖。语法为 AdGuard / Adblock Plus。
  - title: 8 小时自动重建
    details: 订阅地址固定，内容自己更新。最近一次构建 2026.12.05.1152，严重误杀 0 项。
---

## 拦什么

网页横幅、App 开屏、视频贴片、统计埋点、跨站追踪；Cookie 横幅、订阅弹窗、社交按钮（可选包）；已知的钓鱼站与仿冒登录页。

## 不拦什么

微信、支付宝、淘宝、京东、B 站、抖音、网易云、高德这些服务的正常请求。每次构建前拿 42 个关键域名撞一遍，哪个子域被拦会写进报告。

::: warning 不适用
Clash、Surge、Quantumult、hosts。这里是 AdGuard 语法（`||域名^`、`@@`、`##`），导进那些工具不报错，也不会生效。
:::
