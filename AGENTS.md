# AGENTS.md

本文件指导 AI 编码助手（Claude Code / 同类 agent）在本仓库工作。人类文档见 [README.md](README.md)；这里只讲**怎么改、为什么这样改、别搞坏什么**。

## Project Overview

FusionBlock 是一套面向中文环境的 AdGuard 广告拦截规则集。它**不手写规则**，而是把多份公开上游合并、去重、等价化简，并对关键服务做误杀体检。

- 产物由 GitHub Actions 每 8 小时自动生成（`0 0,8,16 * * *` UTC）。
- 人工只改 `fusionblock/`、`tools/` 与文档。
- **直接编辑 `FusionBlock-*.txt` 一定会在下次构建被覆盖，属于无效改动。**

核心承诺是**等价化简**：合并后 AdGuard 拦的东西一条不变，只是条目变少。任何扩大或缩小拦截范围的改动都必须显式声明。

## Critical Rules

1. 不要手改 `FusionBlock-*.txt`、`latest.json` 和 `reports/`，它们是 CI 产物。
2. **产物文件名和位置是对外契约**：订阅地址写在 README、用户的 AdGuard 里也存着，路径一律不许动。五份产物 + `latest.json` 永远在仓库根目录，重构时也不要"顺手"挪进 `dist/` 之类的目录。
3. 加/换上游源：只改 `tools/manifest.json` 一处。拉取清单、缺失检查、各包输入全部由它推导；漏配会被 `Manifest.load()` 直接拒绝，`tests/test_manifest.py` 也会挡。
4. **不要用"体检报告的「关注」条目数"作为改动目标。** 为了把报告数字压下去而加白名单是错误方向 —— 图片/日志/统计类子域（`img2.360buyimg.com`、`cactus.jd.com` 这类）实测就是广告资源。加白必须走 [Domain Verification Protocol](#domain-verification-protocol) 拿证据。
5. 手写例外只写在 `tools/data/whitelist.txt` / `tools/data/cn_protect.txt`，作为源喂进拦截包。已经**不再单独出一份 `FusionBlock-Whitelist.txt`**（内容本来就重复），也别把它加回来；同理 `FusionBlock-Extra-CN.txt` 已下线。
6. push 前先 `git pull --rebase`：CI 每 8 小时推一次 main，本地攒久了必分叉。
7. 订阅地址永远写 `v4.gh-proxy.org` 加速地址，不写 `raw.githubusercontent.com` 原地址作为首选。Gitee 只是代码镜像，不提供订阅，不要再说"订阅走 Gitee"。

## Repository Layout

产物在根目录（对外契约），构建代码在 `fusionblock/`（纯 Python），输入与兼容壳在 `tools/`，`tools/manifest.json` 是唯一的构建口径。

| Path | Role | Owner |
|---|---|---|
| `tools/manifest.json` | **唯一事实源**：上游地址、落盘名、每个产物流包含哪些源；schema v2 起没有 shell 预处理字段 | 人 |
| `fusionblock/manifest.py` | manifest 强类型加载与校验；路径解析、包查询 | 人 |
| `fusionblock/fetch.py` | 并发拉取 + 内容校验 + 条件请求缓存；`GH_FALLBACK=1` 走镜像 | 人 |
| `fusionblock/rules.py` | 规则文本 -> `Rule` 的唯一解析入口；optimize / 体检共用 | 人 |
| `fusionblock/optimize.py` | 合并 / 去重 / 等价化简（纯函数，不碰文件） | 人 |
| `fusionblock/compress.py` | 产物压缩：纯域名网络/例外打包成 `*$to=` / `@@*$to=`（Rust 对应 `core/src/compress.rs`） | 人 |
| `fusionblock/helium.py` | Helium 包（每份 Neon 各一个 `-Helium`）：只域名层；Ads-Helium 按跨源共识过滤，其余只砍非域名层，Annoyance-Helium 留通用元素隐藏，例外全留 | 人 |
| `fusionblock/report.py` | 优化报告渲染 | 人 |
| `fusionblock/output.py` | 产物与报告格式、原子写 | 人 |
| `fusionblock/check.py` | 关键服务体检，产出 `*-CHECK.txt`；会先把 `*$to=` 压缩行展开再查；加关键域名改这里的 `KEY` | 人 |
| `fusionblock/latest.py` | 生成 `latest.json` 构建摘要 | 人 |
| `fusionblock/cli.py` | `python3 -m fusionblock` 的命令入口与流水线编排 | 人 |
| `fusionblock/build_cache.py` | 无变更快速跳过：比对 `.build-cache.json` 与 fetch 写入的输入摘要，一致且产物齐全就直接退出 | 人 |
| `tools/data/whitelist.txt` | 手写通用例外（只有 `@@`），作为源并进产物的「例外规则」段 | 人 |
| `tools/data/cn_protect.txt` | 经 DNS/HTTP 实证的国内服务保护例外 | 人，每条都要有证据 |
| `tests/` | 回归测试：化简语义、格式归一、manifest 校验、体检判定、Helium 取舍、端到端流水线 | 人 |
| `.github/workflows/build.yml` | 只剩触发与提交，构建口径在 `fusionblock/` | 人 |
| `latest.json` | 最新构建摘要（版本/规模/体检），供徽章与文档站报告页读取 | **CI only** |
| `FusionBlock-*.txt` | 产物，订阅地址已发布 | **CI only** |
| `reports/` | 构建报告 | **CI only** |
| `docs/` | VitePress 文档站源码，`deploy-docs.yml` 构建发布到 Pages | 人 |
| `docs/public/enhance.user.js` | 配套用户脚本（构建后随站点发布） | 人 |

## Build Pipeline

```
pytest tests/            ── 回归测试，三种触发（定时/手动/push fusionblock/** 或 tools/**）都先跑
   ↓
python3 -m fusionblock fetch
                         ── 按 manifest.json 并发拉上游到 lists/（已 gitignore），
                            每条源独立校验（HTTP/体积/非 HTML/规则样行），缺源即中止
   ↓
python3 -m fusionblock all --no-fetch
   ├─ build              ── 十个包（五份 Neon + 各自对应的 -Helium）+ reports/*-REPORT.txt，
   │                        全部由 manifest 的 packages 驱动；`builder: helium` 走 fusionblock/helium.py
   │                        手写例外（whitelist + cn_protect）作为源并进「例外规则」段；
   │                        各上游自带的 @@ 同样归到那一段，不另出独立白名单订阅
   ├─ check              ── *-CHECK.txt 体检（哪些包跑由 manifest 的 check 字段决定）
   └─ latest             ── 构建摘要（版本/规模/体检计数），供 README 徽章与文档站组件读取
   ↓
仅有 diff 时 git commit "auto build <UTC>" → push
```

产物组合不在本文档里抄一份 —— 它就是 `tools/manifest.json` 的 `packages` 段，要看在终端：

```bash
python3 -m fusionblock manifest packages                  # 五个包
python3 -m fusionblock manifest args Ads | paste -sd' ' -  # Ads 包吃哪些源
```

两条不会随源清单漂移的口径说明：

- NextDNS 定义集里明确**不接**：`simple_tracking`（仅 613B/38 行，低于拉取门槛且根域被 EasyPrivacy 全覆盖）、`adguard-tracking-protection-filter`（拦功能型 API，误杀风险高，与「宁可少拦」原则冲突）、`meta`（按公司整墙，超出广告拦截范畴）。
- 拉下来**只为取 `@@`** 的源：`unbreak`。

## Rust 核心（core/）

同一套流水线有两份实实现：`fusionblock/`（Python，参照）和 `core/`（Rust，跑得快）。**产物必须逐字节一致**，这是唯一的硬约束。

- CLI 默认优先用 `core/target/release/fbcore`；没编出来、或加了 `--python`、`--dry`、`--limit` 时走 Python。`FB_CORE=/path/to/fbcore` 可指定二进制。
- 构建：`cd core && cargo build --release`（release 开了 lto + panic=abort）。
- 改化简或解析逻辑时**两边一起改**，然后验等价：同一 `--stamp` 各跑一遍，`cmp FusionBlock-*.txt`。`tests/test_core_parity.py` 用一个小仓库锁这件事，二进制不在就跳过。
- `FB_TIMING=1` 打分段耗时到 stderr，正常构建别开。
- **无变更跳过**：`all --no-fetch` 先比对 `.build-cache.json` 与 `lists/.input-digests.json`；输入、构建代码都没变且产物齐全就 0s 级退出，不重写文件。改过 `fusionblock/`、`core/`、manifest 或任一上游内容会自动回落完整构建。`.build-cache.json` 由构建自动更新并提交，别手改。

```bash
python3 -m fusionblock all --no-fetch                    # 走 Rust
python3 -m fusionblock all --no-fetch --python           # 强制 Python
cd core && FB_TIMING=1 ./target/release/fbcore build --root .. --manifest ../tools/manifest.json --packages Ads
```

## Commands

本地跑整条流水线（CI 用的就是这两条）：

```bash
GH_FALLBACK=1 python3 -m fusionblock fetch   # 国内网络必须加，否则 GitHub 源走不通
python3 -m fusionblock all --no-fetch        # 全部包：产物 + 体检 + latest.json
```

只构建 / 只体检指定包：

```bash
python3 -m fusionblock build Ads
python3 -m fusionblock check Ads
```

只想看某个包会怎么化简，不落盘：

```bash
python3 -m fusionblock build --dry Ads
```

单独跑回归测试：

```bash
python3 -m pytest tests/ -q
```

调试参数：`--dry` 只打印报告不写文件；`--limit N` 每个输入只读前 N 行。
拉取默认 6 并发，`--jobs 1` 可复现串行行为；`--no-fetch` 复用 `lists/` 里已有文件。
完整重建要拉 30 MB 以上上游、处理 40 万行级别输入，**别在手机或弱网环境一口气跑全部包**。

## Network Reachability

2026-11-28 在沙箱（Debian 13，出口在中国大陆）实测。CI 的 runner 在海外，**直连即可，不需要镜像**；本节针对本地复现。

**可达（直连 200）**

- `github.com`、`api.github.com` —— 所以 `git clone` 和读仓库元信息没问题
- `gitee.com`
- `filters.adtidy.org`、`easylist-downloads.adblockplus.org`、`easylist.to`
- `secure.fanboy.co.nz`、`pgl.yoyo.org`、`big.oisd.nl`、`small.oisd.nl`
- `malware-filter.gitlab.io`、`anti-ad.net`、`adaway.org`
- `v4.gh-proxy.org` —— 唯一确认可用的 GitHub raw 镜像（同一服务的固定入口，比 `gh-proxy.org` 稳定）

**不可达**

- `raw.githubusercontent.com` → `000`
- `cdn.jsdelivr.net` → `000`
- `dns.google` DoH → 空响应；改用 `dns.alidns.com` / `223.5.5.5`（均 200）
- `pypi.tuna.tsinghua.edu.cn` 的 wheel → `403`，装包改走 `pypi.org`

`fusionblock/fetch.py` 的 `mirror()` 处理这件事：`GH_FALLBACK=1` 时自动把 `raw.githubusercontent.com` 前缀换成 `v4.gh-proxy.org`，不设变量时保持原地址给 CI 用。**manifest.json 里的 GitHub 源一律写成 `raw://...`**（`Source.expanded_url` 会展开成裸地址再交给 `mirror()`）。

### 已失效的上游（勿再加回）

| 源 | 状态 | 替代 |
|---|---|---|
| `easylist-downloads.adblockplus.org/easylist-cookie.txt` | 404（已改名） | `fanboy-cookiemonster.txt` |
| `filters.adtidy.org/extension/adguard-android/filters/15.txt` | 404 | `extension/ublock/filters/15.txt` |
| `urlhaus.abuse.ch/downloads/hostfile/` | 410 Gone（官方下线该导出） | 无直接替代 |
| `hagezi/dns-blocklists/main/adblock/normal.txt` | 404（目录调整） | `light.txt` 仍可用 |
| `jiekouAD/jiekouAD/master/jiekouAD.txt` | 404 | — |
| `halflife/list/master/ad-filter.txt` | 404（旧路径） | `sbwml/halflife-list/master/ad3.txt` 仍可用 |
| `uBlockOrigin/uAssets/master/filters/annoyances.txt` | 200 但仅 417 B | 是索引文件不是规则，别接 |

## Adding an Upstream Source

0. **选源的两个前置判断（2026-12 定）**：

   - **不必找"国内源"**。App 里跑的大多是跨国广告 SDK（AppLovin、ironSource、Mintegral、Pangle、Vungle…），
     它们的域名是全球基础设施，海外源覆盖得往往更细。判断标准是"它拦不拦这些 SDK 域"，不是"作者是不是中国人"。
     现有产物里 `||applovin.com^`、`||ironsrc.com^`、`||mintegral.com^` 都是海外源带来的。
   - **更新频率不是越高越好**，只要快于国产平台换域名的周期（通常数月）就够，周更足矣。
     真正决定质量的是规则形态：是精确子域还是父域整域。整域多的源等于替你做了父域合并，直接排除
     （1Hosts、GoodbyeAds 都因此移出）。
   - 停更超过一年的源先查有没有接替者，别急着加：ADgk（2023-03）、ad-wars（2023-11）、GoodbyeAds（2024-11）已因此移出。
   - 2026-12 复核 HostlistsRegistry：广告类大多已在用。**Dan Pollock's List** 已加入；不接 Peter Lowe（含 `||t.co^`，会拦推文外链）、HaGeZi Normal（净增少却把 Ads-Helium 撑大）、AdRules DNS（多 8.5 万条追踪域，还误拦 `mcdn.bilivideo.com`）、1Hosts Xtra / HaGeZi Pro++ / Ultimate（整域或激进规则）。

1. 先探活，**只按"HTTP 200 且体积 > 20 KB 且首行是规则格式标记"三个条件同时成立才算可用**：

   ```bash
   curl -sL -o t.tmp -w '%{http_code} %{size_download}\n' -A 'Mozilla/5.0' --max-time 40 <url>
   grep -cE '^(\|\||@@|#)' t.tmp   # 规则样行数
   head -3 t.tmp                    # 肉眼确认不是 HTML 错误页
   ```

2. **判断格式**：`fusionblock/rules.py` 直接消化四种写法 —— hosts 格式（`0.0.0.0 domain`，含行尾注释）、`||domain^`、纯域名（`a.com`）、通配符（`*.a.com`）与 dnsmasq（`address=/a.com/b.com/`），纯 `#` 注释行自动跳过。新源**不需要**任何预处理。注意通配符归一会把拦截范围扩到裸域（HaGeZi wildcard 语义即「域及子域」，视为等价），报告里有样例可查。

3. 判断该进哪个包：含 `##` 元素隐藏的进 `Annoyance`；广告/追踪规则分别进 `Ads` / `Privacy`；钓鱼和诈骗进 `Phishing`；恶意软件、木马和风险下载站进 `Malware`。
4. 加进 `tools/manifest.json`：`sources` 里写 name / url / file / group（GitHub 的地址一律写成 `raw://owner/repo/...`，由 `fusionblock/fetch.py` 的 `mirror()` 处理），再到目标包的 `sources` 数组里加上这个名字。缺失检查清单自动跟着变，不需要另外维护。写漏了会被 `tests/test_manifest.py` 拦下。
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
  grep -qxF "||$d^" FusionBlock-Ads-Neon.txt && echo "$d 在列表" || echo "$d 不在"
done
```

`img6.126.net` 的案例：`img1/img2/img3` 本来就在拦截列表、且与 `img6` 共用 `163jiasu.com` 调度和同一组 IP，说明上游是对整个序列一致处理，不是孤立误标 —— **此时单独给 `img6` 加白会造成同族不一致，应撤回。**

反之 `vpic.video.qq.com` 被拦，而同性质的 `mmbiz.qpic.cn`、`res.wx.qq.com` 都没被拦（都走 `tc.qq.com` 体系），这才是**孤立误标**，应加白。

### 输出要求

给域名加白时，在 `tools/data/cn_protect.txt` 里为该条留一行注释写明证据（CNAME 落点 / HTTP 响应特征 / 同族对照结论）。**没有证据的加白要显式标注为"预防性保护"，不得写成事实判断。** 风险不对称时可以选择预防性保护（如微信域），但必须让用户知道这不是验证结论。

## Equivalence Contract（`fusionblock/optimize.py` / `compress.py` / `cosmetic.py`）

改化简器前必读。核心不变量：

1. **不要调整 `fusionblock/optimize.py` 里的删除判定顺序。** `例外覆盖` 在 `祖先覆盖` 之前是必要的：`@@` 例外可以来自任意后缀层，顺序反了会删掉本该保留的规则。
2. **带 `$important` 的规则跳过例外覆盖检查**，因为 `$important` 能盖过 `@@`。别顺手并进普通分支。
2b. **覆盖者自己必须是活下来的规则。** 覆盖集合 `cov` 只能由「已通过危险宽泛 / 微信保护 / 例外覆盖三道筛子」的裸域名规则算出；否则 `||x.com^` 被 `@@` 删掉后，它的 `$important` 兄弟会被「修饰符冗余」顺手带走，等于把拦截范围缩小。实现上是「先算与覆盖无关的删除，再算覆盖」，跑两轮直到集合不变（`optimize()` 里的定点循环），由 `tests/test_optimize.py::test_important_survives_when_bare_rule_exempted` 锁住。
3. **`EXCLUDE` / `EXCLUDE_SUFFIX`（`fusionblock/optimize.py`）是微信保护名单**，`wxs.qq.com` 整个后缀排除。加域之前想清楚，这里的原则是"宁可少拦"。
4. **`DANGER` 只放会拦掉整个顶级后缀的写法**（`||xyz^` 这类）。白名单式枚举，新增要有理由。判定只对**不带 `$domain=` / `$app=` 限定**的规则生效：`||xyz^$third-party,domain=multiup.io` 只在那一个站点生效，删了没有规则接管，属于缩小拦截范围。
5. **`MAXLEN = 8000`**：AdGuard 会静默丢弃超长规则，主动丢弃并计入报告是设计行为，不是 bug。
6. **`merge_candidates()` 只出报告不动手。** 子域合并成父域属于**扩大拦截范围**，会误杀。量化依据见下节。
7. **手写例外文件里只能有 `@@`**，出现拦截规则就是 bug —— 它会被当普通规则拦进去，扩大拦截范围。`tests/test_manifest.py` 和 `tests/test_pipeline.py` 盯着「例外进产物例外段」这条链路。
8. **`compress.py` 的 `$to` 打包必须保持逐规则等价。** 只打包原始文本为 `||domain^` / `@@||domain^$suffix` 的纯 ASCII 域名规则；被 `$badfilter` 指向的域名不参与打包（否则 `$badfilter` 取消不了改名后的规则）；含 `$denyallow` 等不能与 `$to` 同用的修饰符不打包；单行不超过 `MAXLEN = 8000`，超长拆块。兼容性：AdGuard CoreLibs 1.12+、浏览器扩展 TSUrlFilter 2.1.3+ 支持 `$to`，旧版客户端或其它实现不保证识别。
9. **`cosmetic.py` 只合并普通 CSS 的 `##` 选择器列表。** `#@#` 例外保持单词选择器写法；任何在 `#@#` 里出现过的选择器不得并入正选择器列表（TSUrlFilter 按整条选择器匹配例外，合并后例外会失效）。含扩展伪类、`+js(`、`{...}`（如 `{remove:true;}`）的选择器原样保留。通用 `##` 只合并简单纯 CSS 选择器，被通用同选择器覆盖的域名专用规则直接删。同域跨域合并仍受 `MAX_DOMAINS = 40` 与 `MAXLEN = 8000` 限制。
10. **跨列表去重只删 Ads 里的安全类重复域名。** 只处理 Ads 中仅由混合源（`oisd_big` / `hagezi_pro` / `stevenblack`）带入、且同版本 Phishing/Malware 实际保留的纯域名；Ads 专用源也声明过的保留，视为同时有广告和其他类型流量。Helium 按同版本安全列表判断，不拿 Neon 的安全集去砍 Helium。
11. **统计口径分两套。** 报告和构建日志里的网络/例外/元素隐藏数字是压缩前的语义规则数；`latest.json` 的 `rules` 读产物实际行数（压缩后）。两者不同属预期。改压缩逻辑后先跑 pytest，再同 `--stamp` 各跑一遍 Python / Rust 做 `cmp`，最后用 `@adguard/tsurlfilter` 核对转换错误为 0、抽样请求与旧产物无差异。

### `exset` 那个坑（已修，别再改回去）

```python
exset = {r.domain for r in exc if r.kind is Kind.EXC and not r.modifiers}   # 正确
exset = {r.domain for r in exc if r.kind is Kind.NET}                       # 错的：恒为空集
```

历史背景：v2 用裸元组 `(kind, domain, modifiers, raw)`，筛 `k == 'net'` 永不成立，导致「例外覆盖」分支静默失效，构建报告里计数恒为 0，白名单只在 AdGuard 运行时生效。现在 `Rule` 有显式 `kind`，但同一个坑的变体仍然存在：**不要用「没有修饰符」代替「是域名例外」** —— `EXC_PATH`（路径例外）同样没有修饰符，当成域名例外会过度删除。

这两种错法现在都由 `tests/test_optimize.py::test_exception_override` 和 `::test_exception_path_does_not_exempt_domain` 锁住。

## Gotchas

- **报告里的"保留 N 条"只统计网络规则（net）**，不含例外、元素隐藏、未解析。写"总行数"不能用它，以 `wc -l` / `stat -c%s` 为准。
- **纯域名列表源不需要预处理**：`fusionblock/rules.py` 直接归一。注意 URL 判定不能用「以 `http` 开头」，那是 v3 遗留 bug，会把 `httpdns.*` 这类域名整批打进未解析段 —— 现在的判定要求 `://`，并且有回归测试盯着。
- **`##` 元素隐藏规则不参与体检判定**，`fusionblock/check.py` 会直接跳过它们。五个包现在都进体检（`manifest.json` 里五份都标了 `check`），但 Annoyance 的数字只反映网络规则那部分，元素隐藏拦了多少不看。
- **`fusionblock/check.py` 的 `ADWORD` 是整段启发式**（`(^|\.)(ad|stat|track|log|…)(\.|$)`，结尾必须锚定，否则 `login` 会被 `log` 命中、`static` 被 `stat` 命中），词中嵌入关键词的国内厂商日志/监控网关（`clientlog` / `openmonitor` / `loggw` 这类）由 `FUNC_RE` 单列「已知功能域」，不再混进关注/轻微误导读者。KEY 已覆盖 OPPO 系 + 小米 / vivo / 荣耀。
- **体检闸门在 `cli.py` 的 `cmd_all` 里**：任何一份产物的 `severe > 0` 就以退出码 3 结束，`build.yml` 后续的 Commit / Push 自动跳过。改体检或改 `KEY` 时要想到这层：加一条 `||mi.com^$app=…` 不会被误判（severe 只认不带修饰符的规则），加一条 `||mi.com^` 会直接把 CI 卡住。
- **`DANGER` 是硬编码小集合**（`fusionblock/optimize.py`），覆盖不了新的宽泛写法。`fusionblock/check.py` 的 `KEY` 同样是手写的服务清单（以文件为准，别在文档里抄），新增国产源时顺手把当季常用服务补进去 —— 体检只覆盖列出来的那些。
- **环境里没有 `dig` / `nslookup` / `whois`**，`dnspython` 因镜像 403 装不上。DNS 查询一律走 DoH + `curl`，IP 归属走 `ip-api.com`。

## Data Facts

行数、体积、误杀计数**一律现查**，别往本文档里抄 —— 每 8 小时构建一次，抄了就漂：

```bash
cat latest.json                                  # 各包行数 / MB / 体检三类计数
ls reports/ && head -30 reports/FusionBlock-Ads-Neon-REPORT.txt
```

留下的只是**不会随构建变化的结论**：

**父域聚合不值得做。** 体积 Top12 父域实测占比：`appsflyersdk.com` 8,478 行仅 **3.5%**，`amazonaws.com` 0.4%，`2o7.net` 0.3%，其余均 ≤0.3%，全部加起来约 6%。列表主体是 20 万条互不相关的独立域名，压不下去。且 `appsflyersdk.com` 的子域后缀有 33 种、1198 行不符合 `{id}-{type}` 规律，聚合需引入 `*` 跨级通配 —— 为 3.5% 体积承担误伤风险不成立。

**明确禁止父域聚合的共享基础设施域**：`cloudfront.net`(588) / `run.app`(496) / `amazonaws.com`(632) / `web.app`(221) / `firebaseapp.com`(204) / `vivoglobal.com`(207)。前五个是多租户云基础设施，整体拦会大面积误杀正常网站；`vivoglobal.com` 是手机系统服务域。

## Commit & Push

- CI 自己 commit，信息格式 `auto build <YYYY-MM-DD HH:MM UTC>`，人工提交信息不要与它冲突。
- 人工改动用 `docs:` / `tools:` / `feat:` 前缀，并说明改了什么口径。
- `origin` 指向 `https://v4.gh-proxy.org/https://github.com/...`，推送需要凭据；CI 的 push 用 runner 自带 token。
- 改了任何影响产物的东西，**本地先跑一次 `--dry` 确认报告合理**，再提交。

## 文档站字体

正文和标题用霞鹜文楷（`docs/public/assets/fonts/lxgw-wenkai-*.woff2`），只保留站点实际用到的字，两个文件共约 300 KB。改完文案如果某些字变成了系统字体，重跑：

```bash
python3 tools/subset_font.py ~/LXGWWenKai-Regular.ttf ~/LXGWWenKai-Medium.ttf   # 需 fonttools + brotli
```

缺字不会出方框，会退回系统字体，所以忘了重跑只是观感不一致，不影响可读性。

