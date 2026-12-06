# FusionBlock

> 一套给 AdGuard 用的中文广告拦截规则：合并二十八份上游清单，隐私、钓鱼、骚扰元素、DNS 各取专用源，去掉重复和会误伤常用服务的规则，每八小时自动重建。

**文档：<https://liu134921.github.io/FusionBlock/>** · **仓库：<https://github.com/Liu134921/FusionBlock>**

[![Build FusionBlock](https://github.com/Liu134921/FusionBlock/actions/workflows/build.yml/badge.svg)](https://github.com/Liu134921/FusionBlock/actions/workflows/build.yml)
[![最新构建](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FLiu134921%2FFusionBlock%2Fmain%2Flatest.json&label=%E6%9C%80%E6%96%B0%E6%9E%84%E5%BB%BA&query=%24.version)](https://github.com/Liu134921/FusionBlock/blob/main/latest.json)
[![严重误杀](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FLiu134921%2FFusionBlock%2Fmain%2Flatest.json&label=%E4%B8%A5%E9%87%8D%E8%AF%AF%E6%9D%80&query=%24.check.Ads.severe&color=green)](https://github.com/Liu134921/FusionBlock/blob/main/latest.json)

## 这是什么

不是从零写规则，而是把一直在维护的公开源合到一起：去掉重复的、去掉被父域规则完全覆盖的、把会拦掉整个后缀的宽泛规则单独处理，再补几条「别拦我」的手写例外。合并逻辑与代码约定见 [AGENTS.md](AGENTS.md)。

起因是一次微信收不到图片。查出来是列表里一条 `||wxs.qq.com^` 把整个域拦了——图片、头像、表情全走这里，而好几个国内合并列表都带着这条规则。换列表躲不掉，只能在构建时剔掉。

核心承诺是**等价化简**：合并之后，AdGuard 拦的东西一条不变，只是条目变少。

## 它拦什么，不拦什么

拦：网页横幅、App 开屏、视频贴片、统计埋点、跨站追踪、Cookie 横幅、已知的钓鱼和诈骗域名。

不拦：微信、支付宝、淘宝、京东、B 站、抖音、网易云、高德这些常用服务的正常请求。每次构建前拿近五十个关键域名撞一遍，哪个子域被拦会写进报告。

三种格式对外：**Adblock**（就是上面这五份 AdGuard 语法列表）、**DNS**（dnsmasq 的 `address=/域名/#`）、**HOSTS**（`0.0.0.0 域名`）。Clash / mihomo、Surge、Quantumult X 用的 rule-set 也在同一批导出里，见[跨格式导出](#跨格式导出)。规则本体是 AdGuard / Adblock Plus 语法（`||域名^`、`@@` 例外、`##` 元素隐藏），元素隐藏和路径规则那部分在别家工具里没有对应语义，导出只保留域名层。

## 文件

五份产物，全部由 CI 生成，**手改会在下次构建被覆盖**。下表规模是最近一次构建的数，实时值看仓库根目录的 [`latest.json`](https://github.com/Liu134921/FusionBlock/blob/main/latest.json)。

| 文件 | 内容 | 规模 |
|---|---|---|
| `FusionBlock-Ads.txt` | 广告拦截主列表，含元素隐藏与手写例外 | 30.4 万行 / 10.9 MB |
| `FusionBlock-Privacy.txt` | 隐私与追踪（EasyPrivacy） | 5.7 万行 / 1.4 MB |
| `FusionBlock-Phishing.txt` | 钓鱼、仿冒登录页 | 4.1 万行 / 1.9 MB |
| `FusionBlock-Annoyance.txt` | Cookie 横幅、订阅弹窗、社交按钮 | 6.7 万行 / 2.7 MB |
| `FusionBlock-DNS.txt` | DNS 层域名拦截 | 36.6 万行 / 8.2 MB |

手写例外不单独出一份列表——它就在主列表里。通用白名单（`tools/data/whitelist.txt`）加经 DNS/HTTP 实证的国内服务保护（`tools/data/cn_protect.txt`）作为构建输入喂进 `Ads` / `Annoyance` / `DNS`，由 `optimize.py` 写进各包的「例外规则」段。各上游列表自带的例外（uBlock Unbreak、AdGuard / EasyList 内嵌 `@@`）同样归到那一段。以后的误杀修复改的就是这几个输入文件，订了主列表就会自动收到，不用再单独订一份白名单。

`FusionBlock-DNS.txt` 是 36 万行、8.2 MB 的纯域名层，绝大部分内容和 `Ads.txt` 里的域名规则重复，面向 AdGuard Home 这类跑在路由器或 NAS 上的场景；手机端加它主要是多担体积。

## 安装

六个客户端都是「按 URL 加过滤器」，地址在下面「订阅地址」一节，复制粘贴即可。装完之后的差别和边界见文档站的[安装](https://liu134921.github.io/FusionBlock/guide/install.html)页。

### AdGuard for Android

1. 打开 AdGuard → 设置 → 过滤器 → 自定义过滤器
2. 点 `+` → 按 URL 添加，把下面「订阅地址」里的地址逐条加进去
3. 手写例外已经内置在主列表里，不用再单独订白名单
4. 叠多少份由你定。多份列表的 `@@` 与拦截规则会互相盖，叠得越多越难定位是哪条拦的
5. 重启一次 AdGuard，让它重建索引

首次加载 11 MB 的列表会卡几秒，AdGuard 建完缓存之后就正常了。

### AdGuard for Windows

设置 → 应用设置 → 过滤器编辑器 → Custom 分类里按 URL 添加，五份地址和手机端一样。`FusionBlock-DNS.txt` 走「防护 → DNS 保护」，Windows 版认 hosts 风格语法，拦截模式（REFUSED / NXDOMAIN / 自定义 IP）在高级设置里选。注意 7.12 起 AdGuard 开机后默认不自动过滤，得开「在系统启动时启用过滤」。

### AdGuard for Mac

Filters 面板，点列表左下角的 `+` 粘贴订阅地址。同一个面板往下就是 User rules，临时放行加一条 `@@||例子^` 即可。

### AdGuard for iOS

Safari 里：盾牌图标 → Safari protection → Filters → Custom 分类，按 URL 添加。Safari 外只有 DNS 过滤这一条路：防护 → DNS protection → DNS filtering → DNS filters → Add a filter → 粘贴地址 → Next → Add，这里既能挂 `FusionBlock-DNS.txt` 也能挂 hosts 导出。iOS 版按六个内容拦截容器分配规则，iOS 15 起单容器上限 15 万条。自定义过滤器和自定义 DNS 在 iOS 上属于付费功能。

### AdGuard Home

过滤器 → DNS 黑名单 → 添加订阅地址，填同样的地址。跑在 NAS 或路由器上的话，再加一份 `FusionBlock-DNS.txt`。Home 只读域名层，元素隐藏规则在它那里没有意义。

### 浏览器扩展版

也能用，但拦不到 App 内的广告，效果有限。

## 订阅地址

这一节是 **Adblock 格式**（AdGuard 语法），DNS / HOSTS 两种格式见[跨格式导出](#跨格式导出)。国内直连 GitHub 基本拉不动，所以下面给的是 `gh-proxy.org` 加速地址。地址固定，内容每八小时自己更新。

**广告拦截**
```
https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Ads.txt
```

**隐私追踪**
```
https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Privacy.txt
```

**钓鱼站点**
```
https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Phishing.txt
```

**页面骚扰元素**
```
https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Annoyance.txt
```

**DNS 加强（域名层，AdGuard Home / DNS 场景）**
```
https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-DNS.txt
```

要用 GitHub 原地址的话，把前缀 `https://gh-proxy.org/` 去掉即可。如果 `gh-proxy.org` 暂时不可用，可临时换用其他加速前缀（如 `https://ghfast.top/`、`https://gh-proxy.com/`），可信度自行斟酌。

## 跨格式导出

dnsmasq、hosts、Clash / mihomo、Surge、Quantumult X 吃不了 AdGuard 语法里的元素隐藏和路径规则，所以 CI 另外从 `FusionBlock-DNS.txt` 的域名层导出五份纯域名规则集，DNS 与 HOSTS 两种格式各一份，代理客户端三种各一份：

```
https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-dnsmasq.conf
https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-hosts
https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-clash.yaml
https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-surge.list
https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-quantumultx.list
```

约 36 万条域名、五个文件合计 65 MB。它们**不进 git 历史**——每次构建重写 65 MB 会把仓库撑爆——而是滚动覆盖在同一个 release 资产上，地址固定。只导 `||域名^`：`##`、路径规则、带 `$修饰符` 的规则（含 `$badfilter`）、`@@` 例外都不导，所以网页里的横幅弹窗拦不到，误杀也没有就地放行通道。地址见文档站的[地址与格式](https://liu134921.github.io/FusionBlock/guide/feeds.html)页。

## 更新

GitHub Actions 每八小时跑一次构建（北京时间 08:00 / 16:00 / 次日 00:00，实际会晚几分钟到半小时），把上游拉下来重新合并、化简、体检，然后提交。订阅地址不用变，AdGuard 会按列表头部声明的 `Expires: 7 days` 自己来取。

每次构建会在 `reports/` 留下报告，写明载入时合并掉了多少重复、化简删了多少条、以及关键域名的体检结果。

工作流由定时（`schedule`）、手动（`workflow_dispatch`）和 push 触发——`tools/` 或工作流本身有改动推到 main 时自动重建验证，并在构建前跑一遍规则单元测试（`tests/`）。

## 上游源

二十八份上游，外加手写例外：

- [AdGuard Filters](https://github.com/AdguardTeam/AdguardFilters) — Base / Mobile / Chinese / Social Media
- [EasyList](https://easylist.to/) — 国际主规则
- [EasyList China](https://github.com/easylist/easylistchina)
- [EasyPrivacy](https://easylist.to/) — 隐私与追踪
- [HaGeZi DNS Blocklists](https://github.com/hagezi/dns-blocklists) — Light
- [217heidai/adblockfilters](https://github.com/217heidai/adblockfilters)
- [xinggsf/Adblock-Plus-Rule](https://github.com/xinggsf/Adblock-Plus-Rule) — 乘风规则
- [banbendalao/ADgk](https://github.com/banbendalao/ADgk) — 国产安卓补充
- [TG-Twilight/AWAvenue-Ads-Rule](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) — AWAvenue 秋风广告规则，国内 App 开屏与 SDK 广告
- [cjx82630/cjxlist](https://github.com/cjx82630/cjxlist) — CJX Annoyance
- [uBlock Origin uAssets](https://github.com/uBlockOrigin/uAssets) — Privacy / Unbreak
- [OISD](https://oisd.nl/) — Small / Big
- [Fanboy](https://secure.fanboy.co.nz/) — Annoyance / Cookie Monster
- [Peter Lowe](https://pgl.yoyo.org/adservers/) — adservers
- [malware-filter](https://gitlab.com/malware-filter/phishing-filter) — phishing
- [anti-AD](https://github.com/privacy-protection-tools/anti-AD) — DNS 包的域名层
- [StevenBlack hosts](https://github.com/StevenBlack/hosts) — NextDNS 官方推荐组合成员
- [ad-wars](https://github.com/jdlingyu/ad-wars) — 国内视频广告（NextDNS 推荐组合成员）
- [tiuxo hosts](https://github.com/tiuxo/hosts) — 地区广告补充（NextDNS 推荐组合成员）
- [Disconnect](https://disconnect.me/) — ads / malvertising，经 [nextdns/blocklists](https://github.com/nextdns/blocklists) 官方定义集接入

本地重建要带 `GH_FALLBACK=1`，让托管在 GitHub 上的源自动走镜像：

```bash
GH_FALLBACK=1 bash tools/fetch_ci.sh   # 拉上游
bash tools/build.sh                    # 出五份产物 + 体检 + 归拢报告
```

## 增强脚本

规则拦不住的东西——检测到你开了广告拦截就弹遮罩、Cookie 横幅赖着不走、点个链接自己跳到广告页——用一个配套的用户脚本处理。在 AdGuard → 设置 → 扩展里添加这个地址：

```
https://liu134921.github.io/FusionBlock/enhance.user.js
```

它做四件事：拆掉「请关闭广告拦截」的遮罩并恢复页面滚动，拦掉没有用户操作的弹窗和跨域自动跳转，把 AMP 页面换回原页面，清掉 Cookie 横幅和固定底部广告条。GitHub、支付宝、12306、几家银行这些不该动的站已经写进白名单。

在某个站上出了问题，从 AdGuard 的扩展菜单选「在这儿出问题了？停用本扩展」，那个域名就不再处理；地址后面加 `?fboff=1` 也能临时关掉这一次。

## 仓库结构

```
FusionBlock-*.txt      成品规则（五份，订阅地址即此路径，不要移动）
latest.json            最新构建摘要（徽章与报告页读它）
reports/               构建报告与体检报告
tools/
  manifest.json        上游地址 + 每个产物流包含哪些源（加源只改这一处）
  fetch_ci.sh          按 manifest 拉上游
  build.sh             按 manifest 出全部产物 + 体检
  optimize.py          合并 / 去重 / 等价化简（手写例外作为输入并进「例外规则」段）
  export.py            域名层导出：Clash / Surge / Quantumult X / hosts
  check_domains.py     关键服务体检
  data/                人工维护的输入：whitelist.txt、cn_protect.txt（都是 @@）
tests/                 规则回归测试
docs/                  文档站（VitePress 源码，部署到 GitHub Pages）
.github/workflows/     自动构建 + 文档站部署（构建口径在 tools/，这里只管触发与提交）
assets/                赞赏码
```

本地预览 / 构建文档站：

```bash
npm install
npm run docs:dev      # 开发预览
npm run docs:build    # 产物在 docs/.vitepress/dist
```

文档站由 `deploy-docs.yml` 在 `docs/` 变更时自动构建发布；仓库 Settings → Pages 的 Source 需选 **GitHub Actions**。

## 遇到问题

[提个 Issue](https://github.com/Liu134921/FusionBlock/issues)，写清这三样就行：

- 哪个网站、哪个 App
- 具体现象：白屏、图片裂、按钮点不动、收不到消息
- 你的 AdGuard 版本

能截图最好。是某个域名被误杀的话，直接在 Issue 里贴域名，加进 `tools/data/whitelist.txt` 就能修，下次构建随主列表下发。

## 赞赏

如果它帮你省了点时间，可以扫码请我喝一杯。完全自愿，不影响任何功能。

<img src="assets/sponsor.png" alt="微信赞赏码" width="200">

## 许可与致谢

脚本部分 MIT，见 [LICENSE](LICENSE)。规则本身不主张著作权，版权归各上游作者。

本仓库只做合并、去重、化简和体检。发现某条规则本身有问题，也欢迎去上游反馈。

文档站配色来自 [Catppuccin](https://github.com/catppuccin/catppuccin)（Mocha / Latte）；文档站的 VitePress 重构与 NextDNS 源接入由 Trae Agent（GLM-5.3-Flash）协助完成。