# 常见问题

可能撞上的六件事。

## 网站白屏、图片裂、按钮点不动

大概率某个域名被误杀。先在 AdGuard 过滤日志里看是哪条规则，把域名贴到 [Issue](https://github.com/Liu134921/FusionBlock/issues) 就能修。能确认「同族域名只有它被拦」，判断更快。

## 微信收不到图片 / 语音

微信相关的放行规则写在主列表的「例外规则」段里，不用你手动加。先确认订阅的 `FusionBlock-Ads.txt` 已更新到最新构建（AdGuard 里点一下刷新），再把 `weixin.qq.com` 相关的拦截记录发出来。

## 订阅地址打不开

确认加的是 `gh-proxy.org` 开头的加速地址，不是 `raw.githubusercontent.com` 原地址。

## 能用在 Clash / Surge 上吗

能，但只到域名层。CI 另外导出 dnsmasq、hosts、Clash / mihomo、Surge、Quantumult X 五份纯域名规则集，地址见[地址与格式](./feeds)，接法和取舍见[其它客户端](./clients)。AdGuard 语法里的 `##` 元素隐藏、路径规则在这些格式里没有对应语义，导过去也不会有效果。

## 体检报告里的「关注」是误杀吗

不一定是。图片、日志、统计类子域被拦多半合理。报告只是线索，不是待办清单——别为了消数字去加白名单。

## 要手动刷新吗

不用。每八小时自动重建，地址不变，AdGuard 按 `Expires` 自己来取。
