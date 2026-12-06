---
layout: home

hero:
  name: FusionBlock
  text: 把广告拦干净，不误伤微信。
  tagline: 合并二十八份上游的中文 AdGuard 过滤器，等价化简，误杀体检，每八小时自己重建。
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
  - title: 只做化简，不手写规则
    details: 二十八份上游合并、去重、等价化简——拦的东西一条不变，条目变少。
  - title: 误杀随构建体检
    details: 每次构建拿近五十个关键域名撞一遍，修复随主列表自动下发。
  - title: 三种格式
    details: AdGuard / DNS / HOSTS 直接给地址；Clash、Surge、Quantumult X 也有。
---

<HomeStats />

## 拦什么，不拦什么

拦网页横幅、App 开屏、视频贴片、统计埋点、钓鱼站。不拦微信、支付宝、淘宝、京东、B 站、抖音、网易云、高德的正常请求。

## 各客户端拦到哪

| 客户端 | 加哪几份 | 加在哪里 | 拦到哪 |
|---|---|---|---|
| AdGuard for Android | 五份都吃 | 设置 → 过滤器 → 自定义过滤器 | 网页 + App |
| AdGuard for Windows | 前四份 + DNS | 过滤器编辑器；DNS 那份走「防护 → DNS 保护」 | 网页 + App |
| AdGuard for Mac | 前四份 + DNS | Filters 面板左下角的 +；DNS 那份走 DNS 保护 | 网页 + App |
| AdGuard for iOS | 前四份 + DNS、hosts | Safari protection → Filters；后两者进 DNS filters | Safari + DNS 层 |
| AdGuard Home | 只吃 DNS 那份 | 过滤器 → DNS 黑名单 | 只有域名层 |
| 浏览器扩展 | 前四份 | uBlock Origin / AdGuard 扩展的自定义过滤器 | 只有浏览器里 |

桌面版和 Android 版覆盖最全；Home 只有域名层，扩展只管浏览器。步骤和地址见[安装](/guide/install)。

::: tip 其它客户端
dnsmasq、hosts、Clash / Surge / Quantumult X 的域名层导出见[其它客户端](/guide/clients)。
:::
