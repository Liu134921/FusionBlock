# FusionBlock

> AdGuard 广告拦截规则，35 份上游并成 5 份，每 8 小时重建。

[![Build FusionBlock](https://github.com/Liu134921/FusionBlock/actions/workflows/build.yml/badge.svg)](https://github.com/Liu134921/FusionBlock/actions/workflows/build.yml)
[![最新构建](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FLiu134921%2FFusionBlock%2Fmain%2Flatest.json&label=%E6%9C%80%E6%96%B0%E6%9E%84%E5%BB%BA&query=%24.version)](https://github.com/Liu134921/FusionBlock/blob/main/latest.json)

## 简介

五份：广告、隐私、钓鱼、恶意软件、骚扰。每份分 Neon（完整版）和 Helium（轻量、稳定）。

## 内容

拦广告、追踪、钓鱼、恶意软件和页面骚扰元素。只提供 **AdGuard / Adblock 语法**，分 Neon 和 Helium 两档。

## 安装

详情见文档站的[安装](https://fusionblock.gravlens.zh.kg/install.html)页。

### Neon

#### 广告 Neon

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Ads-Neon.txt
```

#### 隐私 Neon

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Privacy-Neon.txt
```

#### 钓鱼 Neon

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Phishing-Neon.txt
```

#### 恶意软件 Neon

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Malware-Neon.txt
```

#### 骚扰 Neon

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Annoyance-Neon.txt
```

### Helium

#### 广告 Helium

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Ads-Helium.txt
```

#### 隐私 Helium

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Privacy-Helium.txt
```

#### 钓鱼 Helium

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Phishing-Helium.txt
```

#### 恶意软件 Helium

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Malware-Helium.txt
```

#### 骚扰 Helium

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Annoyance-Helium.txt
```

## 更新

每 8 小时自动更新。

## 上游源

35 份上游：

* [AdGuard Filters](https://github.com/AdguardTeam/AdguardFilters) — Base / Mobile / Chinese / Social Media / Cookie / Popups / Mobile App Banners / Other Annoyances / Widgets
* [EasyList](https://easylist.to/) — 国际主规则
* [EasyPrivacy](https://easylist.to/) — 隐私与追踪
* [ShadowWhisperer Tracking List](https://github.com/ShadowWhisperer/BlockLists) — 统计、诊断、位置与公网 IP 探测域
* [HaGeZi DNS Blocklists](https://github.com/hagezi/dns-blocklists) — Multi PRO 的 Light 轻量版
* [217heidai/adblockfilters](https://github.com/217heidai/adblockfilters)
* [xinggsf/Adblock-Plus-Rule](https://github.com/xinggsf/Adblock-Plus-Rule) — 乘风规则
* [TG-Twilight/AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) — AWAvenue 秋风广告规则，国内 App 开屏与 SDK 广告
* [cjx82630/cjxlist](https://github.com/cjx82630/cjxlist) — CJX Annoyance
* [uBlock Origin uAssets](https://github.com/uBlockOrigin/uAssets) — Privacy / Unbreak / Badware
* [OISD](https://oisd.nl/) — big
* [anti-AD](https://anti-ad.net/) — AdGuard 专用中文补充，重点域名层
* [HalfLife](https://github.com/sbwml/halflife-list) — 国内合并规则（乘风视频 / EasyList China / CJX）
* [Cats-Team/AdRules](https://github.com/Cats-Team/AdRules) — 国内补充：国内 App 广告 SDK（含 Pangle 主域）+ 大量元素隐藏，每日更新
* [Fanboy](https://secure.fanboy.co.nz/) — Annoyance
* [malware-filter](https://gitlab.com/malware-filter/phishing-filter) — phishing
* [URLhaus](https://urlhaus.abuse.ch/) — 恶意软件分发主机（malware-filter hosts 导出）
* [Phishing Army](https://phishing.army/) — 钓鱼域名（AdGuard HostlistsRegistry 收录）
* [MetaMask ETH Phishing Detect](https://github.com/MetaMask/eth-phishing-detect) — 加密钱包钓鱼站点
* [Spam404](https://github.com/Spam404/lists) — 垃圾推广、欺诈与恶意下载站
* [Geoffrey Frogeye First-party Trackers](https://hostfiles.frogeye.fr/) — 第一方追踪与统计端点
* [Matomo Referrer Spam List](https://github.com/matomo-org/referrer-spam-list) — 垃圾引荐来源
* [DurableNapkin Scam Blocklist](https://github.com/durablenapkin/scamblocklist) — 诈骗站点（AdGuard filter 256）
* [StevenBlack hosts](https://github.com/StevenBlack/hosts) — 通用 hosts 汇总
* [Dan Pollock's List](https://someonewhocares.org/hosts/zero/hosts) — 经典 hosts 广告与追踪域名（AdGuard HostlistsRegistry 收录）

## 脚本 Lithium

```
https://fusionblock.gravlens.zh.kg/enhance.user.js
```

站点打不开就用代理地址：

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/docs/public/enhance.user.js
```

## 遇到问题

有问题[提 Issue](https://github.com/Liu134921/FusionBlock/issues)，能带上截图最好。

## 赞赏

觉得有用可以赞助一点，多谢。

<img src="assets/sponsor.png" alt="微信赞赏码" width="200">

## 许可与致谢

脚本部分 MIT，见 [LICENSE](LICENSE)。规则本身不主张著作权，版权归各上游作者。

哪条规则本身有问题，欢迎去上游反馈。

文档站配色来自 [Catppuccin](https://github.com/catppuccin/catppuccin)（Mocha / Latte）
