# 开发与贡献

改脚本，别改产物。仓库里有两类东西：`tools/` 和文档是人改的，`FusionBlock-*.txt` 与 `reports/` 是 CI 写的。

## 仓库结构

| 路径 | 作用 |
| --- | --- |
| `tools/manifest.json` | 上游地址 + 每个产物流包含哪些源，**加源只改这一处** |
| `tools/fetch_ci.sh` | 按 manifest 拉上游，任一拉不到就整体中止 |
| `tools/build.sh` | 按 manifest 出五份产物 + 跑体检 + 归拢 `reports/` |
| `tools/optimize.py` | 合并 / 去重 / 化简器，手写例外也在这里并进「例外规则」段 |
| `tools/export.py` | 域名层导出成 dnsmasq / hosts / Clash / Surge / Quantumult X |
| `tools/ruleformat.py` | 规则行格式判别，构建与体检共用 |
| `tools/check_domains.py` | 关键服务体检 |
| `tools/write_latest.py` | 生成 `latest.json` |
| `tools/data/whitelist.txt` | 手写通用例外（只有 `@@`） |
| `tools/data/cn_protect.txt` | 经实证的国内服务保护（只有 `@@`） |
| `tests/` | 回归测试，CI 构建前先跑 |
| `.github/workflows/build.yml` | 触发与提交，构建口径不在这里 |
| `docs/` | 这个文档站（VitePress 源码） |

## 三条硬约束

- 加/换上游只改 `tools/manifest.json`。拉取清单、缺失检查、各包的输入组合都从它推导，漏配会被 `tests/test_manifest.py` 在构建前挡住。
- 手写例外文件里只能有 `@@`，出现拦截规则就是 bug —— `tests/test_manifest.py` 在构建前就会挡住（CI 先跑 pytest 再构建）。
- 改 `optimize.py` 前先读仓库根目录的 [AGENTS.md](https://github.com/Liu134921/FusionBlock/blob/main/AGENTS.md)，删除判定的顺序不能动。

## 本地预览文档站

```bash
npm install
npm run docs:dev    # 开发预览
npm run docs:build  # 构建产物在 docs/.vitepress/dist
```

## 文档站部署

`.github/workflows/deploy-docs.yml` 在 `docs/` 或配置变更时自动构建并发布到 GitHub Pages。首次使用需在仓库 Settings → Pages 把 Source 切到 **GitHub Actions**。

## 提 Issue

[提个 Issue](https://github.com/Liu134921/FusionBlock/issues)，写清这三样就行：

- 哪个网站、哪个 App
- 具体现象：白屏、图片裂、按钮点不动、收不到消息
- 你的 AdGuard 版本

能截图最好。是某个域名被误杀的话，直接在 Issue 里贴域名，加进 `tools/data/whitelist.txt` 就能修。
