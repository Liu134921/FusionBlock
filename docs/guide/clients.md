# 其它客户端

规则本体是 AdGuard / Adblock Plus 语法。Clash、Surge、Quantumult X、hosts 表达不了元素隐藏和路径规则，所以 CI 另外导出四份**纯域名**规则集，内容来自 DNS 包的域名层。

## 四个地址

| 目标 | 格式 | 地址 |
|---|---|---|
| Clash / mihomo | rule-provider（yaml） | `https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-clash.yaml` |
| Surge | rule-set | `https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-surge.list` |
| Quantumult X | filter | `https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-quantumultx.list` |
| hosts | `0.0.0.0 域名` | `https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-hosts` |

约 36 万条域名，四个文件合计 55 MB 左右。它们不进 git 历史（每次构建重写出 55 MB 会把仓库撑爆），而是滚动覆盖在同一个 release 资产上，所以**下载地址固定**。国内直连不稳时，照旧可以在前面加 `https://gh-proxy.org/` 前缀。

## 各工具怎么接

### Clash / mihomo

```yaml
rule-providers:
  fusionblock:
    type: http
    behavior: domain
    url: "https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-clash.yaml"
    path: ./ruleset/fusionblock.yaml
    interval: 86400

rules:
  - RULE-SET,fusionblock,REJECT
  # 你自己的直连 / 代理兜底规则
```

`behavior: domain` 对应 payload 里的 `DOMAIN-SUFFIX` 行；mihomo 也接受把 `payload` 当 `classical` 直接读。

### Surge

```ini
[Rule]
RULE-SET,https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-surge.list,REJECT
```

### Quantumult X

```ini
[filter_remote]
https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-quantumultx.list, tag=FusionBlock, force-remote=true
```

### hosts

```bash
curl -L -o fusionblock-hosts \
  https://github.com/Liu134921/FusionBlock/releases/download/exports/fusionblock-hosts
```

AdAway、Pi-hole 的块列表、路由器插件、本地 hosts 拼接都能直接用。AdGuard for iOS 的「DNS filters」这一栏官方写明既能加 DNS 过滤器也能加 hosts 文件，填这个地址就行。36 万行这个量级会明显拖慢系统 hosts 文件的解析，路由器 / AdAway 这类专用消费端更合适。

## 和 AdGuard 版的差别

导出只保留 `||域名^` 这一类规则，其余按目标格式的表达能力丢掉：

| 输入 | 处理 |
|---|---|
| `||a.com^` 纯域名 | 导出 |
| `##.ad-banner` 元素隐藏 | 不导，那些格式里没有对应语义 |
| `||a.com/path^`、正则、通配符 | 不导 |
| `||a.com^$3p` / `$redirect=` / `$badfilter` | 不导。`$badfilter` 是撤销别的规则，硬导反而会把不该拦的拦掉 |
| `@@||a.com^` 例外 | 不导。hosts / rule-set 里做反向放行不可靠，宁可少拦 |

结果就是：**网页里的横幅、弹窗、贴片这些导出拦不到**，它们靠元素隐藏规则；导出拦的是域名层的广告与追踪域。完整效果需要 AdGuard 系客户端，两者不是同一套覆盖面。

::: warning 没有放行通道
例外规则不导出，所以某条域名要是误杀了，Clash / hosts 这边没有就地放行的办法——只能在客户端里自己加例外，或者等上游修。AdGuard 版会随主列表自动带上手写例外。
:::
