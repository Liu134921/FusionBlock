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

::: tip 其它客户端
dnsmasq、hosts、Clash / Surge / Quantumult X 的域名层导出见[地址与格式](/guide/feeds)。
:::
