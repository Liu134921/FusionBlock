# FusionBlock

> AdGuard 专用的广告拦截规则。27 份公开上游合并成四份，去掉重复和会误伤的规则，每 8 小时重建。

[![Build FusionBlock](https://github.com/Liu134921/FusionBlock/actions/workflows/build.yml/badge.svg)](https://github.com/Liu134921/FusionBlock/actions/workflows/build.yml)
[![最新构建](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FLiu134921%2FFusionBlock%2Fmain%2Flatest.json&label=%E6%9C%80%E6%96%B0%E6%9E%84%E5%BB%BA&query=%24.version)](https://github.com/Liu134921/FusionBlock/blob/main/latest.json)

## 简介

按用途分四份：广告、隐私、钓鱼、骚扰。每份再配一个 Lite。

## 内容

拦网页横幅、App 开屏、视频贴片、统计埋点、跨站追踪、Cookie 横幅、已知的钓鱼和诈骗域名。只提供 **AdGuard / Adblock 语法**，分 Normal 和 Lite 两档。

## 安装

详情见文档站的[安装](https://fusionblock.gravlens.zh.kg/install.html)页。

### Normal

#### 广告拦截

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Ads.txt
```

#### 隐私追踪

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Privacy.txt
```

#### 钓鱼站点

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Phishing.txt
```

#### 页面骚扰元素

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Annoyance.txt
```

### Lite

#### 广告 Lite

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Ads-Lite.txt
```

#### 隐私 Lite

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Privacy-Lite.txt
```

#### 钓鱼 Lite

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Phishing-Lite.txt
```

#### 骚扰 Lite

```
https://v4.gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Annoyance-Lite.txt
```

## 更新

每 8 小时自动更新。

## 上游源

27 份上游：

* [AdGuard Filters](https://github.com/AdguardTeam/AdguardFilters) — Base / Mobile / Chinese / Social Media
* [EasyList](https://easylist.to/) — 国际主规则
* [EasyList China](https://github.com/easylist/easylistchina)
* [EasyPrivacy](https://easylist.to/) — 隐私与追踪
* [HaGeZi DNS Blocklists](https://github.com/hagezi/dns-blocklists) — Light、Multi PRO
* [217heidai/adblockfilters](https://github.com/217heidai/adblockfilters)
* [xinggsf/Adblock-Plus-Rule](https://github.com/xinggsf/Adblock-Plus-Rule) — 乘风规则
* [TG-Twilight/AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) — AWAvenue 秋风广告规则，国内 App 开屏与 SDK 广告
* [cjx82630/cjxlist](https://github.com/cjx82630/cjxlist) — CJX Annoyance
* [uBlock Origin uAssets](https://github.com/uBlockOrigin/uAssets) — Privacy / Unbreak
* [OISD](https://oisd.nl/) — big
* [anti-AD](https://anti-ad.net/) — AdGuard 专用中文补充，重点域名层
* [HalfLife](https://github.com/sbwml/halflife-list) — 国内合并规则（乘风视频 / EasyList China / CJX）
* [Cats-Team/AdRules](https://github.com/Cats-Team/AdRules) — 国内补充：国内 App 广告 SDK（含 Pangle 主域）+ 大量元素隐藏，每日更新
* [Fanboy](https://secure.fanboy.co.nz/) — Annoyance / Cookie Monster
* [malware-filter](https://gitlab.com/malware-filter/phishing-filter) — phishing
* [StevenBlack hosts](https://github.com/StevenBlack/hosts) — 通用 hosts 汇总
* [tiuxo hosts](https://github.com/tiuxo/hosts) — 地区广告补充
* [Disconnect](https://disconnect.me/) — ads / malvertising
* [Dan Pollock's List](https://someonewhocares.org/hosts/zero/hosts) — 经典 hosts 广告与追踪域名（AdGuard HostlistsRegistry 收录）

## 增强脚本

```
https://fusionblock.gravlens.zh.kg/enhance.user.js
```

打不开 github.io 就用代理地址：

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
