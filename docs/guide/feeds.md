# 地址与格式

同一批规则给三种格式：**Adblock**（AdGuard 语法）、**DNS**（dnsmasq）、**HOSTS**。前两组的地址直接列在下面，代理客户端用的另外几种格式收在末尾的可展开分组里。

全部走 `gh-proxy.org` 加速 —— 国内直连 GitHub 基本拉不动。地址固定，内容每八小时自己变；手写例外已经并进主列表，没有单独的白名单。

<FormatLinks />

## 三种格式的差别

| 格式 | 写法 | 谁吃它 | 拦得到什么 |
|---|---|---|---|
| Adblock | `\|\|域名^`，另有 `##` 元素隐藏、`@@` 例外 | AdGuard 全家、uBlock Origin、AdGuard 扩展 | 网页 + App，含页面里的横幅弹窗 |
| DNS | `address=/域名/#` | dnsmasq、OpenWrt、SmartDNS | 只有域名层 |
| HOSTS | `0.0.0.0 域名` | AdAway、Pi-hole、本地 hosts 拼接 | 只有域名层 |

DNS 和 HOSTS 是把 DNS 包的域名层换个写法重出，域名数量一致（约 36 万条），内容不比 AdGuard 版多。AdGuard 版独有的是 `##` 元素隐藏和 `@@` 例外这两类：网页里的横幅、弹窗、贴片靠元素隐藏拦，误杀放行靠例外规则，那些在 hosts / rule-set 里没有对应语义，所以导出里没有。

::: tip 用 GitHub 原地址
把前缀 `https://gh-proxy.org/` 去掉即可。加速站暂时不可用时，可临时换别的公共前缀（如 `https://ghfast.top/`、`https://gh-proxy.com/`），可信度自行斟酌。
:::
