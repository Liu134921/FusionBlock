# 常见问题

## 网站白屏、图片裂、按钮点不动

大概率误杀。在 AdGuard 过滤日志里看是哪条规则拦的，把域名贴到 [Issue](https://github.com/Liu134921/FusionBlock/issues) 就能修。

## 微信收不到图片 / 语音

放行规则内置在主列表里，不用手动加白名单。先把 `FusionBlock-Ads.txt` 刷新到最新构建，还不行就把拦截记录发 [Issue](https://github.com/Liu134921/FusionBlock/issues)。

## 订阅地址打不开

用 `gh-proxy.org` 开头的加速地址，不要用 GitHub 原地址。

## 能用在 Clash / Surge 上吗

能，但只拦域名层。地址见[地址与格式](./feeds)。

## 要手动刷新吗

不用。每八小时自动重建，地址不变，AdGuard 到点自己取。
