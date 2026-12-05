# 文件说明

七份产物，各管一段。仓库根目录的 `FusionBlock-*.txt` 全部由 CI 生成，手改会在下一次构建被覆盖。

| 文件 | 内容 | 规模 | 建议 |
| --- | --- | --- | --- |
| `FusionBlock-Ads.txt` | 广告主列表，含元素隐藏 | 约 29 万行 / 10.6 MB | 开 |
| `FusionBlock-Privacy.txt` | 隐私与追踪 | 约 5.7 万行 / 1.4 MB | 开 |
| `FusionBlock-Phishing.txt` | 钓鱼与仿冒登录页 | 约 4.1 万行 / 1.9 MB | 开 |
| `FusionBlock-Whitelist.txt` | 例外规则，只放行 | 约 7.3 千条 / 0.4 MB | **必开** |
| `FusionBlock-Annoyance.txt` | Cookie 横幅、弹窗 | 约 6.7 万行 / 2.7 MB | 可选 |
| `FusionBlock-DNS.txt` | DNS 层域名拦截 | 约 36.6 万行 / 8.2 MB | 仅 Home |
| `FusionBlock-Extra-CN.txt` | anti-AD 单独打包 | 约 10.1 万行 / 2.1 MB | 不建议 |

::: warning Extra-CN 不推荐
覆盖更广，误杀也明显更多。只在你想进一步收紧国内广告时考虑。
:::

::: tip DNS 包别加到手机上
36 万行、8.2 MB，只会拖慢加载，而且它的绝大部分内容和 `Ads.txt` 里的域名层规则重复。它面向的是 AdGuard Home 这类在路由器或 NAS 上跑的场景。
:::

规模是近似值（行数含注释与分段标题，随上游浮动）；精确到个位的实时数字在[构建报告](../dev/report.md)页，由 `latest.json` 驱动，页面自己更新。
