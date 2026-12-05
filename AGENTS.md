# AGENTS.md

本文件指导 AI 编码助手（Claude Code / 同类 agent）在本仓库工作。人类文档见 [README.md](README.md)；这里只讲**怎么改、为什么这样改、别搞坏什么**。

## Project Overview

FusionBlock 是一套面向中文环境的 AdGuard 广告拦截规则集。它**不手写规则**，而是把多份公开上游合并、去重、等价化简，并对关键服务做误杀体检。

- 产物由 GitHub Actions 每 8 小时自动生成（`0 0,8,16 * * *` UTC）。
- 人工只改 `tools/` 与文档。
- **直接编辑 `FusionBlock-*.txt` 一定会在下次构建被覆盖，属于无效改动。**

核心承诺是**等价化简**：合并后 AdGuard 拦的东西一条不变，只是条目变少。任何扩大或缩小拦截范围的改动都必须显式声明。

## Critical Rules

1. 不要手改 `FusionBlock-*.txt` 和 `reports/`，它们是 CI 产物。
2. 加/换上游源：改 `tools/fetch_ci.sh` **和** `.github/workflows/build.yml` 的 `--in`，两处必须同步。只改一处会导致源被拉下来但不参与任何产物。
3. 订阅地址永远写 `gh-proxy.org` 加速地址，不写 `raw.githubusercontent.com` 原地址作为首选。Gitee 只是代码镜像，不提供订阅，不要再说"订阅走 Gitee"。
4. **不要用"体检报告的「关注」条目数"作为改动目标。** 为了把报告数字压下去而加白名单是错误方向 —— 图片/日志/统计类子域（`img2.360buyimg.com`、`cactus.jd.com` 这类）实测就是广告资源。加白必须走 [Domain Verification Protocol](#domain-verification-protocol) 拿证据。
5. 不要把 `FusionBlock-Extra-CN.txt` 加进推荐四件套，README 和介绍页都把它标为"不建议启用"。
6. push 前先 `git pull --rebase`：CI 每 8 小时推一次 main，本地攒久了必分叉。

## Repository Layout

| Path | Role | Owner |
|---|---|---|
| `tools/fetch_ci.sh` | 上游地址表；任一份拉不到就整体中止 | 人 |
| `tools/optimize.py` | 合并 / 去重 / 等价化简器，所有产物由它生成 | 人 |
| `tools/check_domains.py` | 关键服务体检，产出 `*-CHECK.txt` | 人，加关键域名改这里的 `KEY` |
| `tools/whitelist.txt` | 白名单头部与手写例外 | 人 |
| `tools/cn_protect.txt` | 经 DNS/HTTP 实证的国内服务保护例外 | 人，每条都要有证据 |
| `.github/workflows/build.yml` | 构建流程、各产物的上游组合、提交推送 | 人 |
| `tests/` | optimize.py 回归测试（等价化简语义 + 格式归一） | 人 |
| `latest.json` | 最新构建摘要（版本/规模/体检），供徽章与文档站报告页读取 | **CI only** |
| `FusionBlock-*.txt` | 产物 | **CI only** |
| `reports/` | 构建报告 | **CI only** |
| `docs/` | VitePress 文档站源码，`deploy-docs.yml` 构建发布到 Pages | 人 |
| `docs/public/enhance.user.js` | 配套用户脚本（构建后随站点发布） | 人 |

## Build Pipeline

```
pytest tests/     ── 规则回归测试，三种触发（定时/手动/push tools/**）都先跑
   ↓
fetch_ci.sh       ── 拉上游到 lists/（已 gitignore）
   ↓
optimize.py       ── 各产物 + 各 -REPORT.txt
   ↓              白名单 = tools/whitelist.txt + unbreak 的 @@ + AdGuard/EasyList 内嵌 @@ + cn_protect
check_domains.py  ── *-CHECK.txt 体检
   ↓
latest.json       ── 构建摘要（版本/规模/体检计数），供徽章与文档站 /dev/report 读取
   ↓
reports/ 归拢 → 仅有 diff 时 git commit "auto build <UTC>" → push
```

产物的上游组合写在 `build.yml` 里，不在脚本里。当前口径（2026-12-05 接入 NextDNS 官方定义集后）：

- `Ads` ← adguard_base / adguard_mobile / adguard_chinese / easylistchina / hagezi_light / heidai / xinggsf + easylist / adgk / cjx_annoyance / ublock_privacy / oisd_small **+ stevenblack / adwars / tiuxo_ads / disconnect_ads / disconnect_malvert（2026-12-05，均出自 nextdns/blocklists 官方定义集）**
- `Annoyance` ← fanboy_annoyance + fanboy_cookie **+ adguard_social（2026-12-05，AdGuard 官方社交过滤）**（元素隐藏为主）
- `DNS` ← adguard_dnsfilter + oisd_big + yoyo + antiad_norm（仅推荐 AdGuard Home / DNS）
- `Privacy` ← EasyPrivacy
- `Phishing` ← Phishing（malware-filter）
- `Extra-CN` ← antiad
- `Whitelist` ← whitelist.txt + unbreak + 上述各源的 `@@`

NextDNS 定义集里明确**不接**的：`simple_tracking`（仅 613B/38 行，低于拉取门槛且根域被 EasyPrivacy 全覆盖）、`adguard-tracking-protection-filter`（拦功能型 API，误杀风险高，与「宁可少拦」原则冲突）、`meta`（按公司整墙，超出广告拦截范畴）。

拉下来**只为取 `@@`** 的源：`unbreak`。完整源清单以 `fetch_ci.sh` 为准，不要在文档里另抄一份数字——它会漂。

## Commands

CI 全量构建（无需手动执行，理解即可）：

```bash
bash tools/fetch_ci.sh
export FB_STAMP=$(TZ=Asia/Shanghai date +%Y.%m.%d.%H%M)
```

本地复现（国内网络必须加 `GH_FALLBACK=1`，否则 5 个 GitHub 源全 000）：

```bash
GH_FALLBACK=1 bash tools/fetch_ci.sh
```

单独重建某个包：

```bash
FB_STAMP=$(TZ=Asia/Shanghai date +%Y.%m.%d.%H%M) python3 tools/optimize.py \
  --in lists/adguard_base.txt lists/adguard_mobile.txt lists/adguard_chinese.txt \
       lists/easylistchina.txt lists/hagezi_light.txt lists/heidai.txt lists/xinggsf.txt \
       lists/easylist.txt lists/adgk.txt lists/cjx_annoyance.txt lists/ublock_privacy.txt \
       lists/oisd_small.txt lists/unbreak.txt tools/whitelist.txt tools/cn_protect.txt \
  --name FusionBlock-Ads.txt --title 'FusionBlock Ads' --desc '...' --outdir .
```

体检：

```bash
python3 tools/check_domains.py FusionBlock-Ads.txt
```

回归测试（改 `optimize.py` / `check_domains.py` 前后必跑，CI 三种触发也会先跑）：

```bash
python3 -m pytest tests/ -q
```

调试参数：`--dry` 只打印报告不写文件；`--limit N` 每个输入只读前 N 行，适合快速试跑。
完整重建要拉 30 MB 以上上游，纯 Python 单线程处理 40 万行级别输入，**别在手机或弱网环境一口气跑全部包**。

## Network Reachability

2026-11-28 在沙箱（Debian 13，出口在中国大陆）实测。CI 的 runner 在海外，**直连即可，不需要镜像**；本节针对本地复现。

**可达（直连 200）**

- `github.com`、`api.github.com` —— 所以 `git clone` 和读仓库元信息没问题
- `gitee.com`
- `filters.adtidy.org`、`easylist-downloads.adblockplus.org`、`easylist.to`
- `secure.fanboy.co.nz`、`pgl.yoyo.org`、`big.oisd.nl`、`small.oisd.nl`
- `malware-filter.gitlab.io`、`anti-ad.net`、`adaway.org`
- `gh-proxy.org` —— 唯一确认可用的 GitHub raw 镜像

**不可达**

- `raw.githubusercontent.com` → `000`
- `cdn.jsdelivr.net` → `000`
- `dns.google` DoH → 空响应；改用 `dns.alidns.com` / `223.5.5.5`（均 200）
- `pypi.tuna.tsinghua.edu.cn` 的 wheel → `403`，装包改走 `pypi.org`

`fetch_ci.sh` 用 `mirror()` 函数处理这件事：`GH_FALLBACK=1` 时自动把 `raw.githubusercontent.com` 前缀换成 `gh-proxy.org`，不设变量时保持原地址给 CI 用。**新增 GitHub 源时务必走这个函数，不要硬编码裸 `raw.githubusercontent.com`。**

### 已失效的上游（勿再加回）

| 源 | 状态 | 替代 |
|---|---|---|
| `easylist-downloads.adblockplus.org/easylist-cookie.txt` | 404（已改名） | `fanboy-cookiemonster.txt` |
| `filters.adtidy.org/extension/adguard-android/filters/15.txt` | 404 | `extension/ublock/filters/15.txt` |
| `urlhaus.abuse.ch/downloads/hostfile/` | 410 Gone（官方下线该导出） | 无直接替代 |
| `hagezi/dns-blocklists/main/adblock/normal.txt` | 404（目录调整） | `light.txt` 仍可用 |
| `jiekouAD/jiekouAD/master/jiekouAD.txt` | 404 | — |
| `halflife/list/master/ad-filter.txt` | 404 | — |
| `uBlockOrigin/uAssets/master/filters/annoyances.txt` | 200 但仅 417 B | 是索引文件不是规则，别接 |

## Adding an Upstream Source

1. 先探活，**只按"HTTP 200 且体积 > 20 KB 且首行是规则格式标记"三个条件同时成立才算可用**：

   ```bash
   curl -sL -o t.tmp -w '%{http_code} %{size_download}\n' -A 'Mozilla/5.0' --max-time 40 <url>
   grep -cE '^(\|\||@@|#)' t.tmp   # 规则样行数
   head -3 t.tmp                    # 肉眼确认不是 HTML 错误页
   ```

2. **判断格式**：`optimize.py` v3.1 起直接消化四种写法 —— hosts 格式（`0.0.0.0 domain`，含行尾注释）、`||domain^`、纯域名（`a.com`）、通配符（`*.a.com`）与 dnsmasq（`address=/a.com/b.com/`），纯 `#` 注释行自动跳过。`lists/antiad_norm.txt` 的 awk 预归一链路保留兼容，新源**不需要**再做预处理。注意通配符归一会把拦截范围扩到裸域（HaGeZi wildcard 语义即"域及子域"，视为等价），报告里有样例可查。

3. 判断该进哪个包：含 `##` 元素隐藏的进 `Annoyance`；纯域名/DNS 层的进 `DNS`；混合的内容规则才进 `Ads`。**不要为了"合并"把 DNS 层大列表塞进 Ads** —— AdGuard DNS Filter 单份 4.8 MB / 19.7 万条，混进去会让手机端加载体积翻倍，且对浏览器扩展毫无用处。
4. 加进 `fetch_ci.sh`（走 `dl` + `mirror`）与 `build.yml` 对应包的 `--in`，并把文件名同步加进 `fetch_ci.sh` 末尾的缺失检查清单。
5. 跑一次构建 + 体检，**对比关注项的新增**，误杀增量走 [Domain Verification Protocol](#domain-verification-protocol) 处理。

## Domain Verification Protocol

判断"某域名到底是不是广告"不能靠命名猜。2026-11-28 对 18 个域名做过完整验证，方法论如下。

### 三层证据，缺一不可

| 层 | 手段 | 有效信号 | 局限 |
|---|---|---|---|
| 1. CNAME 链 | DoH：`https://dns.alidns.com/resolve?name=X&type=CNAME` | 落到 `*alipaydns.com` / `entry.clientlog.*` / `*-ads.*` → 埋点或广告；落到业务自有网关、厂商自建 IDC、`tc.qq.com` 内容体系 → 功能服务 | 需要逐跳展开（最多 6 跳） |
| 2. IP 归属 / ASN | `ip-api.com/batch`（免费，批量 ≤50，注意限速） | 厂商自建 IDC（如 OPPO 的 AS23724）是强信号 | **单看无效**：广告域与内容域共用 `alikunlun` / `cdngslb` / `tbcache` 等公共 CDN，IP 完全分不出来 |
| 3. HTTP 响应 | `curl` 实测，看 `Server` 头、`Content-Type`、响应体 | 最有说服力的一层 | 很多域根路径返回 403/404 或超时，拿不到特征 |

实测过的判定样例：

- `httpdns.music.163.com/d` → `200 {"client":{"ip":"…","line":"0"}}` = 标准 HTTPDNS 接口，**功能服务**
- `gvideo.qpic.cn` → `403 Server: Lego Server`，与 CNAME `svideolego-dk.sched.dcloudstc.com` 互相印证，**内容分发**
- `collect.alipay.com` → `200 {"code":200,"code_v2":501}`，CNAME 是专用采集域 `collect.alipaydns.com`，**埋点，拦之合理**
- `apsrgeo.amap.com` 走 `ingress.amap.com` 统一网关，而同父域的 `optimus-ads.amap.com` 走 `alikunlun` CDN —— **同父域内路径分叉是强区分依据**
- `ads.heytapmobi.com` → **NXDOMAIN**，域名已不存在，规则本身是死条目

### 同族对照（区分"有意拦截"与"孤立误标"）

**这是最容易救回错误判断的一步。** 加白某个子域前，先查它的兄弟域是不是也在列表里：

```bash
for i in 1 2 3 4 5 6 7 8; do
  d="img$i.126.net"
  grep -qxF "||$d^" FusionBlock-Ads.txt && echo "$d 在列表" || echo "$d 不在"
done
```

`img6.126.net` 的案例：`img1/img2/img3` 本来就在拦截列表、且与 `img6` 共用 `163jiasu.com` 调度和同一组 IP，说明上游是对整个序列一致处理，不是孤立误标 —— **此时单独给 `img6` 加白会造成同族不一致，应撤回。**

反之 `vpic.video.qq.com` 被拦，而同性质的 `mmbiz.qpic.cn`、`res.wx.qq.com` 都没被拦（都走 `tc.qq.com` 体系），这才是**孤立误标**，应加白。

### 输出要求

给域名加白时，在 `tools/cn_protect.txt` 里为该条留一行注释写明证据（CNAME 落点 / HTTP 响应特征 / 同族对照结论）。**没有证据的加白要显式标注为"预防性保护"，不得写成事实判断。** 风险不对称时可以选择预防性保护（如微信域），但必须让用户知道这不是验证结论。

## Equivalence Contract（`optimize.py`）

改 `optimize.py` 前必读。核心不变量：

1. **不要调整 `optimize()` 里的删除判定顺序。** `例外覆盖` 在 `祖先覆盖` 之前是必要的：`@@` 例外可以来自任意后缀层，顺序反了会删掉本该保留的规则。
2. **`KEEP_ON_IMPORTANT`（带 `$important` 的规则）跳过例外覆盖检查**，因为 `$important` 能盖过 `@@`。别顺手并进普通分支。
3. **`EXCLUDE` / `EXCLUDE_SUFFIX` 是微信保护名单**，`wxs.qq.com` 整个后缀排除。加域之前想清楚，这里的原则是"宁可少拦"。
4. **`DANGER` 只放会拦掉整个顶级后缀的写法**（`||xyz^` 这类）。白名单式枚举，新增要有理由。
5. **`MAXLEN = 8000`**：AdGuard 会静默丢弃超长规则，主动丢弃并计入报告是设计行为，不是 bug。
6. **`merge_candidates()` 只出报告不动手。** 子域合并成父域属于**扩大拦截范围**，会误杀。量化依据见下节。
7. **白名单只放 `@@`**，里面出现拦截规则就是 bug；`build.yml` 用 `grep '^@@'` 兜底，新增例外来源时保持同样过滤。

### ⚠️ 待合入：`exset` 恒为空集的 bug（第 169 行）

```python
exset = {d for k, d, m, l in exc if k == 'net' and m == ''}   # ← 恒为空集
```

`load()` 给例外规则打的 `kind` 只会是 `'exc'` 或 `'exc_path'`（第 144 / 150 / 156 行），筛 `k == 'net'` **永远不成立**。后果：上面第 1 条描述的「例外覆盖」分支实际上从未删除过任何规则，各次构建报告里这一项的计数始终为 0 —— 也就是说**白名单在构建期一直没生效**，只靠 AdGuard 运行时的过滤器优先级。

修复（已验证，见 `fb2/deliver/optimize.py`）：

```diff
-exset = {d for k, d, m, l in exc if k == 'net' and m == ''}
+exset = {d for k, d, m, l in exc if k == 'exc' and m == ''}
```

**不要用 `if m == ''` 代替**：`exc_path`（路径例外）的 `m` 同样是空串，会把路径例外误当域名例外用，导致过度删除。

修复后实测影响：Ads 包「例外覆盖 −18」、DNS 包「−11」。合入后各包的构建报告和 README 行数都要重出。

## Gotchas

- **报告里的"保留 N 条"只统计网络规则（net）**，不含例外、元素隐藏、未解析。写"总行数"不能用它，以 `wc -l` / `stat -c%s` 为准。
- **纯域名列表源必须预处理**，否则整份掉进"未解析"段（见 Adding an Upstream Source 第 2 步）。
- **`##` 元素隐藏规则不参与体检判定**，`check_domains.py` 会直接跳过它们，所以 Annoyance 包的体检数字没有参考意义。
- **`check_domains.py` 的 `ADWORD` 是段前缀启发式**（`(^|\.)(ad|stat|track|log|…)`），词中嵌入关键词的国内厂商日志/监控网关（`clientlog` / `openmonitor` / `loggw` 这类）由 `FUNC_RE` 单列「已知功能域」，不再混进关注/轻微误导读者。KEY 已覆盖 OPPO 系 + 小米 / vivo / 荣耀。
- **`DANGER` 是硬编码小集合**，覆盖不了新的宽泛写法；`check_domains.py` 的 `KEY` 里"系统服务"目前只有 OPPO 系（`oplus` / `coloros` / `heytapmobi` / `heytap` / `oppomobile`），小米、vivo、荣耀的域没进体检 —— 加国产源时要顺手补。
- **环境里没有 `dig` / `nslookup` / `whois`**，`dnspython` 因镜像 403 装不上。DNS 查询一律走 DoH + `curl`，IP 归属走 `ip-api.com`。

## Data Facts（2026-11-28 实测）

| 项 | 值 |
|---|---|
| Ads 扩充前 | 208,480 行 / 8.59 MB |
| Ads 扩充后 | 253,719 行 / 9.9 MB（+21.7%） |
| Annoyance 包 | 56,142 行 / 2.2 MB |
| DNS 包 | 261,709 行 / 6.1 MB |
| 严重误杀 | Ads 0，DNS 0 |
| 关注项 | Ads 15（与扩充前持平），DNS 16 |
| 上游拉取 | 23 份全部 200，`lists/` 合计约 30 MB |

**父域聚合不值得做。** 体积 Top12 父域实测占比：`appsflyersdk.com` 8,478 行仅 **3.5%**，`amazonaws.com` 0.4%，`2o7.net` 0.3%，其余均 ≤0.3%，全部加起来约 6%。列表主体是 20 万条互不相关的独立域名，压不下去。且 `appsflyersdk.com` 的子域后缀有 33 种、1198 行不符合 `{id}-{type}` 规律，聚合需引入 `*` 跨级通配 —— 为 3.5% 体积承担误伤风险不成立。

**明确禁止父域聚合的共享基础设施域**：`cloudfront.net`(588) / `run.app`(496) / `amazonaws.com`(632) / `web.app`(221) / `firebaseapp.com`(204) / `vivoglobal.com`(207)。前五个是多租户云基础设施，整体拦会大面积误杀正常网站；`vivoglobal.com` 是手机系统服务域。

## Commit & Push

- CI 自己 commit，信息格式 `auto build <YYYY-MM-DD HH:MM UTC>`，人工提交信息不要与它冲突。
- 人工改动用 `docs:` / `tools:` / `feat:` 前缀，并说明改了什么口径。
- `origin` 指向 `https://v4.gh-proxy.org/https://github.com/...`，推送需要凭据；CI 的 push 用 runner 自带 token。
- 改了任何影响产物的东西，**本地先跑一次 `--dry` 确认报告合理**，再提交。
