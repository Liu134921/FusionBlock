# 文件说明

七份产物，各管一段。仓库根目录的 `FusionBlock-*.txt` 全部由 CI 生成，手改会在下一次构建被覆盖。

| 文件 | 内容 | 规模 | 建议 |
| --- | --- | --- | --- |
| `FusionBlock-Ads.txt` | 广告主列表，含元素隐藏 | 260,810 行 / 10.5 MB | 开 |
| `FusionBlock-Privacy.txt` | 隐私与追踪 | 56,916 行 / 1.5 MB | 开 |
| `FusionBlock-Phishing.txt` | 钓鱼与仿冒登录页 | 40,573 行 / 2.0 MB | 开 |
| `FusionBlock-Whitelist.txt` | 例外规则，只放行 | 7,324 条 / 425 KB | **必开** |
| `FusionBlock-Annoyance.txt` | Cookie 横幅、弹窗 | 56,192 行 / 2.2 MB | 可选 |
| `FusionBlock-DNS.txt` | DNS 层域名拦截 | 365,457 行 / 8.6 MB | 仅 Home |
| `FusionBlock-Extra-CN.txt` | anti-AD 单独打包 | 100,674 行 / 2.2 MB | 不建议 |

::: warning Extra-CN 不推荐
覆盖更广，误杀也明显更多。只在你想进一步收紧国内广告时考虑。
:::

::: tip DNS 包别加到手机上
36 万行、8.6 MB，只会拖慢加载，而且它的绝大部分内容和 `Ads.txt` 里的域名层规则重复。它面向的是 AdGuard Home 这类在路由器或 NAS 上跑的场景。
:::

数据取自 2026.12.05.1152 构建，行数含注释与分段标题，会随上游更新浮动。
