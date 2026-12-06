---
layout: home

hero:
  name: FusionBlock
  text: 把广告拦干净，不误伤微信。
  tagline: 五份 AdGuard 过滤器，合并二十八份上游清单。去重、化简、把会误伤常用服务的规则单挑出来，再拿近五十个关键域名过一遍体检。订阅之后，它每八小时自己重建。
  actions:
    - theme: brand
      text: 安装
      link: /guide/install
    - theme: alt
      text: 地址与格式
      link: /guide/feeds
    - theme: alt
      text: GitHub
      link: https://github.com/Liu134921/FusionBlock

features:
  - title: 5 份过滤器
    details: Ads / Privacy / Phishing / Annoyance / DNS，各管一段。手写例外内置在主列表里，不用单独订。
  - title: 28 个上游源
    details: 不手写规则，只做合并、去重、等价化简。上游本身出问题，去对应项目反馈。
  - title: 约 83 万行规则
    details: 全部由 CI 生成，手改会在下次构建被覆盖。语法为 AdGuard / Adblock Plus。
  - title: 8 小时自动重建
    details: 订阅地址固定，内容自己更新。另有 DNS / HOSTS 格式，以及 Clash / Surge / Quantumult X 的 rule-set。实时规模与体检结果见[构建报告](/dev/report)。
---

## 拦什么

网页横幅、App 开屏、视频贴片、统计埋点、跨站追踪；Cookie 横幅、订阅弹窗、社交按钮；已知的钓鱼站与仿冒登录页。

## 不拦什么

微信、支付宝、淘宝、京东、B 站、抖音、网易云、高德这些服务的正常请求。每次构建前拿近五十个关键域名撞一遍，哪个子域被拦会写进报告。

## 各客户端拦到哪

五份列表叫 Ads / Privacy / Phishing / Annoyance / DNS，前四份靠元素隐藏拦页面里的横幅弹窗，DNS 那份是纯域名层。

| 客户端 | 加哪几份 | 加在哪里 | 拦到哪 |
|---|---|---|---|
| AdGuard for Android | 五份都吃 | 设置 → 过滤器 → 自定义过滤器 | 网页 + App |
| AdGuard for Windows | 前四份 + DNS | 过滤器编辑器；DNS 那份走「防护 → DNS 保护」 | 网页 + App |
| AdGuard for Mac | 前四份 + DNS | Filters 面板左下角的 +；DNS 那份走 DNS 保护 | 网页 + App |
| AdGuard for iOS | 前四份 + DNS、hosts | Safari protection → Filters；后两者进 DNS filters | Safari + DNS 层 |
| AdGuard Home | 只吃 DNS 那份 | 过滤器 → DNS 黑名单 | 只有域名层 |
| 浏览器扩展 | 前四份 | uBlock Origin / AdGuard 扩展的自定义过滤器 | 只有浏览器里 |

AdGuard Home 只读域名层，`##` 元素隐藏在它那里没有意义；浏览器扩展只在浏览器里干活，App 内的广告看不到。桌面版和 Android 版才是完整覆盖面。步骤和地址见[安装](/guide/install)。

::: tip 其它客户端
Clash / mihomo、Surge、Quantumult X、hosts、dnsmasq 拿不到 `##` 元素隐藏和路径规则，CI 从域名层另出五份导出，见[其它客户端](/guide/clients)。
:::
