# FusionBlock

> 一套给 AdGuard 用的中文广告拦截规则：合并二十八份上游清单，隐私、钓鱼、骚扰元素、DNS 各取专用源，去掉重复和会误伤常用服务的规则，每八小时自动重建。

**文档：<https://liu134921.github.io/FusionBlock/>** · **仓库：<https://github.com/Liu134921/FusionBlock>**

[![Build FusionBlock](https://github.com/Liu134921/FusionBlock/actions/workflows/build.yml/badge.svg)](https://github.com/Liu134921/FusionBlock/actions/workflows/build.yml)
[![最新构建](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FLiu134921%2FFusionBlock%2Fmain%2Flatest.json&label=%E6%9C%80%E6%96%B0%E6%9E%84%E5%BB%BA&query=%24.version)](https://liu134921.github.io/FusionBlock/dev/report.html)
[![严重误杀](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FLiu134921%2FFusionBlock%2Fmain%2Flatest.json&label=%E4%B8%A5%E9%87%8D%E8%AF%AF%E6%9D%80&query=%24.check.Ads.severe&color=green)](https://liu134921.github.io/FusionBlock/dev/report.html)

## 这是什么

不是从零写规则，而是把一直在维护的公开源合到一起：去掉重复的、去掉被父域规则完全覆盖的、把会拦掉整个后缀的宽泛规则单独处理，再补一份「别拦我」的白名单。合并逻辑与代码约定见 [AGENTS.md](AGENTS.md)。

起因是一次微信收不到图片。查出来是列表里一条 `||wxs.qq.com^` 把整个域拦了——图片、头像、表情全走这里，而好几个国内合并列表都带着这条规则。换列表躲不掉，只能在构建时剔掉。

核心承诺是**等价化简**：合并之后，AdGuard 拦的东西一条不变，只是条目变少。

## 它拦什么，不拦什么

拦：网页横幅、App 开屏、视频贴片、统计埋点、跨站追踪、Cookie 横幅、已知的钓鱼和诈骗域名。

不拦：微信、支付宝、淘宝、京东、B 站、抖音、网易云、高德这些常用服务的正常请求。每次构建前拿近五十个关键域名撞一遍，哪个子域被拦会写进报告。

不适用：Clash、Surge、Quantumult、hosts 这类工具。这里是 AdGuard / Adblock Plus 语法（`||域名^`、`@@` 例外、`##` 元素隐藏），导进上面那些工具不会报错，但也不会有任何效果。

## 文件

七份产物，全部由 CI 生成，**手改会在下次构建被覆盖**。下表规模是最近一次构建的数，实时值看 [报告页](https://liu134921.github.io/FusionBlock/dev/report.html)（数据源就是仓库根目录的 `latest.json`）。

| 文件 | 内容 | 规模 | 建议 |
|---|---|---|---|
| `FusionBlock-Ads.txt` | 广告拦截主列表，含元素隐藏 | 29.3 万行 / 10.6 MB | 建议开 |
| `FusionBlock-Privacy.txt` | 隐私与追踪（EasyPrivacy） | 5.7 万行 / 1.4 MB | 建议开 |
| `FusionBlock-Phishing.txt` | 钓鱼、仿冒登录页 | 4.1 万行 / 1.9 MB | 建议开 |
| `FusionBlock-Whitelist.txt` | 手写例外（通用 + 国内服务保护），各列表自带例外不在这里复制 | 十几条 / <0.1 MB | **必开** |
| `FusionBlock-Annoyance.txt` | Cookie 横幅、订阅弹窗、社交按钮 | 6.7 万行 / 2.7 MB | 可选 |
| `FusionBlock-DNS.txt` | DNS 层域名拦截 | 36.6 万行 / 8.2 MB | 仅 AdGuard Home |
| `FusionBlock-Extra-CN.txt` | anti-AD 单独打包 | 10.1 万行 / 2.1 MB | 不建议 |

白名单是当过滤器订阅加的，不用手动往用户规则里粘。它只装手写例外：通用白名单，外加经 DNS/HTTP 实证的国内服务保护（`tools/data/cn_protect.txt`）。各拦截列表自带的例外（uBlock Unbreak、AdGuard / EasyList 内嵌 `@@`）不再复制进来——它们本来就在各列表的「例外规则」段，订阅哪份就带着哪份的例外。后续的误杀修复也走这份白名单下发，所以别漏。

`FusionBlock-DNS.txt` 不要加到手机上——36 万行、8.2 MB，只会拖慢加载，而且它的绝大部分内容和 `Ads.txt` 里的域名层规则重复。它面向的是 AdGuard Home 这类在路由器或 NAS 上跑的场景。

## 安装

### AdGuard for Android

1. 打开 AdGuard → 设置 → 过滤器 → 自定义过滤器
2. 点 `+` → 按 URL 添加，把下面「订阅地址」里的地址逐条加进去
3. 白名单那份别漏，误杀修复会从它下发
4. 如果你之前叠了别的列表，建议只留这几份生效，叠太多是误杀的主要来源
5. 重启一次 AdGuard，让它重建索引

首次加载 11 MB 的列表会卡几秒，AdGuard 建完缓存之后就正常了。

### AdGuard Home

过滤器 → DNS 黑名单 → 添加订阅地址，填同样的地址。跑在 NAS 或路由器上的话，再加一份 `FusionBlock-DNS.txt`。

### 浏览器扩展版

也能用，但拦不到 App 内的广告，效果有限。

## 订阅地址

国内直连 GitHub 基本拉不动，所以下面给的是 `gh-proxy.org` 加速地址。地址固定，内容每八小时自己更新。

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

**白名单（必加）**
```
https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Whitelist.txt
```

**可选：页面骚扰元素**
```
https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-Annoyance.txt
```

**可选：DNS 加强（仅 AdGuard Home / DNS）**
```
https://gh-proxy.org/https://raw.githubusercontent.com/Liu134921/FusionBlock/main/FusionBlock-DNS.txt
```

要用 GitHub 原地址的话，把前缀 `https://gh-proxy.org/` 去掉即可。如果 `gh-proxy.org` 暂时不可用，可临时换用其他加速前缀（如 `https://ghfast.top/`、`https://gh-proxy.com/`），可信度自行斟酌。

## 更新

GitHub Actions 每八小时跑一次构建（北京时间 08:00 / 16:00 / 次日 00:00，实际会晚几分钟到半小时），把上游拉下来重新合并、化简、体检，然后提交。订阅地址不用变，AdGuard 会按列表头部声明的 `Expires: 7 days` 自己来取。

每次构建会在 `reports/` 留下报告，写明载入时合并掉了多少重复、化简删了多少条、以及关键域名的体检结果。

工作流由定时（`schedule`）、手动（`workflow_dispatch`）和 push 触发——`tools/` 或工作流本身有改动推到 main 时自动重建验证，并在构建前跑一遍规则单元测试（`tests/`）。

## 上游源

二十八份上游 + 一份手写白名单：

- [AdGuard Filters](https://github.com/AdguardTeam/AdguardFilters) — Base / Mobile / Chinese / Social Media
- [EasyList](https://easylist.to/) — 国际主规则
- [EasyList China](https://github.com/easylist/easylistchina)
- [EasyPrivacy](https://easylist.to/) — 隐私与追踪
- [HaGeZi DNS Blocklists](https://github.com/hagezi/dns-blocklists) — Light
- [217heidai/adblockfilters](https://github.com/217heidai/adblockfilters)
- [xinggsf/Adblock-Plus-Rule](https://github.com/xinggsf/Adblock-Plus-Rule) — 乘风规则
- [banbendalao/ADgk](https://github.com/banbendalao/ADgk) — 国产安卓补充
- [cjx82630/cjxlist](https://github.com/cjx82630/cjxlist) — CJX Annoyance
- [uBlock Origin uAssets](https://github.com/uBlockOrigin/uAssets) — Privacy / Unbreak
- [OISD](https://oisd.nl/) — Small / Big
- [Fanboy](https://secure.fanboy.co.nz/) — Annoyance / Cookie Monster
- [Peter Lowe](https://pgl.yoyo.org/adservers/) — adservers
- [malware-filter](https://gitlab.com/malware-filter/phishing-filter) — phishing
- [anti-AD](https://github.com/privacy-protection-tools/anti-AD) — Extra-CN 与 DNS 包
- [StevenBlack hosts](https://github.com/StevenBlack/hosts) — NextDNS 官方推荐组合成员
- [ad-wars](https://github.com/jdlingyu/ad-wars) — 国内视频广告（NextDNS 推荐组合成员）
- [tiuxo hosts](https://github.com/tiuxo/hosts) — 地区广告补充（NextDNS 推荐组合成员）
- [Disconnect](https://disconnect.me/) — ads / malvertising，经 [nextdns/blocklists](https://github.com/nextdns/blocklists) 官方定义集接入

本地重建要带 `GH_FALLBACK=1`，让托管在 GitHub 上的源自动走镜像：

```bash
GH_FALLBACK=1 bash tools/fetch_ci.sh   # 拉上游
bash tools/build.sh                    # 出七份产物 + 体检 + 归拢报告
```

## 可选：增强脚本

规则拦不住的东西——检测到你开了广告拦截就弹遮罩、Cookie 横幅赖着不走、点个链接自己跳到广告页——用一个配套的用户脚本处理。在 AdGuard → 设置 → 扩展里添加这个地址：

```
https://liu134921.github.io/FusionBlock/enhance.user.js
```

它做四件事：拆掉「请关闭广告拦截」的遮罩并恢复页面滚动，拦掉没有用户操作的弹窗和跨域自动跳转，把 AMP 页面换回原页面，清掉 Cookie 横幅和固定底部广告条。GitHub、支付宝、12306、几家银行这些不该动的站已经写进白名单。

在某个站上出了问题，从 AdGuard 的扩展菜单选「在这儿出问题了？停用本扩展」，那个域名就不再处理；地址后面加 `?fboff=1` 也能临时关掉这一次。

## 仓库结构

```
FusionBlock-*.txt      成品规则（七份，订阅地址即此路径，不要移动）
latest.json            最新构建摘要（徽章与报告页读它）
reports/               构建报告与体检报告
tools/
  manifest.json        上游地址 + 每个产物流包含哪些源（加源只改这一处）
  fetch_ci.sh          按 manifest 拉上游
  build.sh             按 manifest 出全部产物 + 体检
  optimize.py          合并 / 去重 / 等价化简
  check_domains.py     关键服务体检
  whitelist.py         白名单装配
  data/                人工维护的输入：whitelist.txt、cn_protect.txt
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

能截图最好。是某个域名被误杀的话，直接在 Issue 里贴域名，加进白名单就能修。

## 赞赏

如果它帮你省了点时间，可以扫码请我喝一杯。完全自愿，不影响任何功能。

<img src="assets/sponsor.png" alt="微信赞赏码" width="200">

## 许可与致谢

脚本部分 MIT，见 [LICENSE](LICENSE)。规则本身不主张著作权，版权归各上游作者。

本仓库只做合并、去重、化简和体检。发现某条规则本身有问题，也欢迎去上游反馈。

文档站配色来自 [Catppuccin](https://github.com/catppuccin/catppuccin)（Mocha / Latte）；文档站的 VitePress 重构与 NextDNS 源接入由 Trae Agent（GLM-5.3-Flash）协助完成。