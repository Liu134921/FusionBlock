# 上游源

不手写规则，只做合并、去重、化简、体检。上游本身出问题，去对应项目反馈。

源清单只有一份：[`tools/manifest.json`](https://github.com/Liu134921/FusionBlock/blob/main/tools/manifest.json)。下表只是"都来自谁"的索引，逐条地址和分组以 manifest 为准。

| 来源 | 用于 |
| --- | --- |
| [AdGuard Filters](https://github.com/AdguardTeam/AdguardFilters) | Base / Mobile / Chinese / Social Media |
| [EasyList](https://easylist.to/) | 国际主规则 + China + EasyPrivacy |
| [HaGeZi](https://github.com/hagezi/dns-blocklists) | DNS Blocklists · Light |
| [217heidai](https://github.com/217heidai/adblockfilters) | adblockfilters |
| [xinggsf](https://github.com/xinggsf/Adblock-Plus-Rule) | 乘风补充规则 |
| [ADgk](https://github.com/banbendalao/ADgk) | 国产安卓补充 |
| [AWAvenue 秋风广告规则](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) | 国内 App 开屏与 SDK 广告 · Ads + DNS |
| [CJX](https://github.com/cjx82630/cjxlist) | Annoyance 中文补充 |
| [uBlock Origin](https://github.com/uBlockOrigin/uAssets) | uAssets · Privacy / Unbreak |
| [OISD](https://oisd.nl/) | Small / Big |
| [Fanboy](https://secure.fanboy.co.nz/) | Annoyance + Cookie Monster |
| [Peter Lowe](https://pgl.yoyo.org/adservers/) | adservers |
| [malware-filter](https://gitlab.com/malware-filter/phishing-filter) | phishing |
| [anti-AD](https://github.com/privacy-protection-tools/anti-AD) | DNS 包的域名层 |
| [StevenBlack hosts](https://github.com/StevenBlack/hosts) | NextDNS 官方推荐组合 · Ads |
| [ad-wars](https://github.com/jdlingyu/ad-wars) | 国内视频广告 · Ads |
| [tiuxo hosts](https://github.com/tiuxo/hosts) | 地区广告补充 · Ads |
| [Disconnect](https://disconnect.me/) | ads / malvertising · Ads |
| [nextdns/blocklists](https://github.com/nextdns/blocklists) | 官方定义集（上四行的来源依据） |

新接的源不一定让列表变长。AWAvenue 秋风广告规则 980 条纯域名规则里，九成以上现有源已经覆盖，剩下几条正是 `wxs.qq.com` 这类我们刻意放行的域 —— 接它进来是为了上游互相兜底，不是净增条目。合并阶段的去重与祖先覆盖见[工作原理](../dev/engine)。

## 本地重建

国内网络必须带 `GH_FALLBACK=1`，否则托管在 GitHub 上的源全部 000：

```bash
GH_FALLBACK=1 bash tools/fetch_ci.sh   # 拉上游到 lists/
bash tools/build.sh                        # 出五份产物 + 体检 + 归拢 reports/
python3 -m pytest tests/ -q            # 化简语义与 manifest 一致性回归
```

要单独看一个包会怎么化简：`bash tools/build.sh --dry Ads`。完整源清单以 [tools/manifest.json](https://github.com/Liu134921/FusionBlock/blob/main/tools/manifest.json) 为准，文档里不另抄数字——它会漂。
