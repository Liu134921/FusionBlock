# 开发与贡献

改脚本，别改产物。仓库里有两类东西：`tools/` 和文档是人改的，`FusionBlock-*.txt` 与 `reports/` 是 CI 写的。

## 仓库结构

| 路径 | 作用 |
| --- | --- |
| `tools/fetch_ci.sh` | 上游地址表，任一拉不到就整体中止 |
| `tools/optimize.py` | 合并 / 去重 / 化简器 |
| `tools/check_domains.py` | 关键服务体检 |
| `tools/whitelist.txt` | 白名单头部与手写例外 |
| `tools/cn_protect.txt` | 经实证的国内服务保护 |
| `.github/workflows/build.yml` | 构建流程与产物组合 |
| `docs/` | 这个文档站（VitePress 源码） |

## 三条硬约束

- 加源要同时改 `fetch_ci.sh` 和 `build.yml` 的 `--in`，只改一处等于白拉。
- 白名单里只能有 `@@`，出现拦截规则就是 bug。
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

能截图最好。是某个域名被误杀的话，直接在 Issue 里贴域名，加进白名单就能修。
