# 文件说明

五份产物，各管一段。仓库根目录的 `FusionBlock-*.txt` 全部由 CI 生成，手改会在下一次构建被覆盖。

| 文件 | 内容 | 规模 |
| --- | --- | --- |
| `FusionBlock-Ads.txt` | 广告主列表，含元素隐藏与手写例外 | 约 30 万行 / 10.9 MB |
| `FusionBlock-Privacy.txt` | 隐私与追踪 | 约 5.7 万行 / 1.4 MB |
| `FusionBlock-Phishing.txt` | 钓鱼与仿冒登录页 | 约 4.1 万行 / 1.9 MB |
| `FusionBlock-Annoyance.txt` | Cookie 横幅、弹窗，以元素隐藏为主 | 约 6.7 万行 / 2.7 MB |
| `FusionBlock-DNS.txt` | DNS 层纯域名，面向 AdGuard Home / DNS | 约 36.6 万行 / 8.2 MB |
| `exports/…`（release 资产） | 同一批域名导成 dnsmasq / hosts，另有 Clash / Surge / Quantumult X 的 rule-set | 约 36 万条 / 65 MB |

::: tip 没有单独的白名单
手写例外（`tools/data/whitelist.txt` + `tools/data/cn_protect.txt`）作为构建输入直接并进各包的「例外规则」段，订了主列表就带着它们。误杀修复改的是这两个输入文件，随主列表下发，不用再加订阅。
:::

::: tip DNS 包是给域名层的
36 万行、8.2 MB，绝大部分内容和 `Ads.txt` 里的域名规则重复，加到手机上主要是多担体积。它面向的是 AdGuard Home、iOS DNS 过滤、路由器 / NAS 这类只吃域名的场景。
:::

规模是近似值（行数含注释与分段标题，随上游浮动）；精确到个位的实时数字在[构建报告](../dev/report.md)页，由 `latest.json` 驱动，页面自己更新。
