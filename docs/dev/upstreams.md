# 上游源

二十八个源，一个清单。不手写规则，只做合并、去重、化简、体检。上游本身出问题，去对应项目反馈。

| 来源 | 用于 |
| --- | --- |
| [AdGuard Filters](https://github.com/AdguardTeam/AdguardFilters) | Base / Mobile / Chinese / Social Media |
| [EasyList](https://easylist.to/) | 国际主规则 + China + EasyPrivacy |
| [HaGeZi](https://github.com/hagezi/dns-blocklists) | DNS Blocklists · Light |
| [217heidai](https://github.com/217heidai/adblockfilters) | adblockfilters |
| [xinggsf](https://github.com/xinggsf/Adblock-Plus-Rule) | 乘风补充规则 |
| [ADgk](https://github.com/banbendalao/ADgk) | 国产安卓补充 |
| [CJX](https://github.com/cjx82630/cjxlist) | Annoyance 中文补充 |
| [uBlock Origin](https://github.com/uBlockOrigin/uAssets) | uAssets · Privacy / Unbreak |
| [OISD](https://oisd.nl/) | Small / Big |
| [Fanboy](https://secure.fanboy.co.nz/) | Annoyance + Cookie Monster |
| [Peter Lowe](https://pgl.yoyo.org/adservers/) | adservers |
| [malware-filter](https://gitlab.com/malware-filter/phishing-filter) | phishing |
| [anti-AD](https://github.com/privacy-protection-tools/anti-AD) | Extra-CN 与 DNS 包 |
| [StevenBlack hosts](https://github.com/StevenBlack/hosts) | NextDNS 官方推荐组合 · Ads |
| [ad-wars](https://github.com/jdlingyu/ad-wars) | 国内视频广告 · Ads |
| [tiuxo hosts](https://github.com/tiuxo/hosts) | 地区广告补充 · Ads |
| [Disconnect](https://disconnect.me/) | ads / malvertising · Ads |
| [nextdns/blocklists](https://github.com/nextdns/blocklists) | 官方定义集（上四行的来源依据） |

## 本地重建

国内网络必须带 `GH_FALLBACK=1`，否则托管在 GitHub 上的源全部 000：

```bash
GH_FALLBACK=1 bash tools/fetch_ci.sh
```

完整源清单以 [tools/fetch_ci.sh](https://github.com/Liu134921/FusionBlock/blob/main/tools/fetch_ci.sh) 为准，文档里不另抄数字——它会漂。
