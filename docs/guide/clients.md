# 其它客户端

规则本体是 AdGuard / Adblock Plus 语法。dnsmasq、hosts、Clash、Surge、Quantumult X 表达不了元素隐藏和路径规则，所以 CI 另外从 `FusionBlock-DNS.txt` 的域名层导出五份**纯域名**规则集。

下载地址都在[地址与格式](./feeds)页：DNS 和 HOSTS 两组直接列在页面上，Clash / mihomo、Surge、Quantumult X 收在同页末尾的可展开分组里。这一页只讲各工具从哪里挂上去、以及和 AdGuard 版差在哪。这些格式没有订阅协议，不像 AdGuard 那样填个地址就自动更新——只能改配置或者下文件，客户端不主动拉就得自己拉。

## 各工具挂在哪里

| 目标 | 用哪种导出 | 挂在哪 |
|---|---|---|
| dnsmasq、OpenWrt、SmartDNS | DNS 格式 | 作为一份配置文件放进 dnsmasq 的加载目录（OpenWrt 是 `/etc/dnsmasq.d/`，SmartDNS 用它的 address 名单） |
| AdAway、Pi-hole、本地 hosts | HOSTS 格式 | 客户端里填这个地址当块列表，或者下载后拼进系统 hosts |
| Clash / mihomo | Clash rule-provider | `rule-providers` 指向这个地址，behavior 选 domain，再在 `rules` 里加一条 RULE-SET 走 REJECT |
| Surge | Surge rule-set | `[Rule]` 段加一条 RULE-SET，直接把地址填进去 |
| Quantumult X | filter | `[filter_remote]` 段加这个地址，tag 自己起 |
| AdGuard for iOS | HOSTS 格式 | 官方写明 DNS filters 一栏既能加 DNS 过滤器也能加 hosts 文件，填这个地址就行 |

## 地址为什么固定

五个导出合计 65 MB 左右，每次构建都重新生成。它们不进 git 历史 —— 那样每八小时往历史里塞 65 MB，仓库很快就没法克隆了。CI 把文件滚动覆盖在同一个 release 资产上（tag `exports`），所以**下载地址永远是那五个**，前面加 `https://gh-proxy.org/` 可以走加速。

36 万行这个量级会明显拖慢系统 hosts 文件的解析，路由器 / AdAway 这类专用消费端更合适。

## 和 AdGuard 版的差别

导出只保留 `||域名^` 这一类规则，其余按目标格式的表达能力丢掉：

| 输入 | 处理 |
|---|---|
| `||a.com^` 纯域名 | 导出 |
| `##.ad-banner` 元素隐藏 | 不导，那些格式里没有对应语义 |
| `||a.com/path^`、正则、通配符 | 不导 |
| `||a.com^$3p` / `$redirect=` / `$badfilter` | 不导。`$3p` 只拦第三方、`$redirect=` 是改写而不是拦截，硬导会把拦截范围改掉；`$badfilter` 干脆是撤销别的规则 |
| `@@||a.com^` 例外 | 不导。hosts / rule-set 里做反向放行不可靠，宁可少拦 |

结果就是：**网页里的横幅、弹窗、贴片这些导出拦不到**，它们靠元素隐藏规则；导出拦的是域名层的广告与追踪域。完整效果需要 AdGuard 系客户端，两者不是同一套覆盖面。

::: warning 没有放行通道
例外规则不导出，所以某条域名要是误杀了，Clash / hosts 这边没有就地放行的办法——只能在客户端里自己加例外，或者等上游修。AdGuard 版会随主列表自动带上手写例外。
:::
