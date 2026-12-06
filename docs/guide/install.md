# 安装

六类客户端的装法都在这一页。规则地址按 **Adblock / DNS / HOSTS** 三种格式列在[地址与格式](./feeds)页，这一页只讲各平台从哪里加进去。

## 装哪几份

五份各管一段，取哪几份由你定。手写例外内置在主列表里，没有单独的白名单。每张卡片右下角的行数与体积实时读自最新构建。

<PackChips />

## 分平台安装

<InstallSteps />

### 各平台的差别

| 客户端 | 加订阅的位置 | 吃的格式 | 拦到哪 |
|---|---|---|---|
| AdGuard for Android | 设置 → 过滤器 → 自定义过滤器 | Adblock | 网页 + App |
| AdGuard for Windows | 设置 → 应用设置 → 过滤器编辑器 → Custom 分类；DNS 包走「防护 → DNS 保护」 | Adblock | 网页 + App |
| AdGuard for Mac | Filters 面板左下角的 + | Adblock | 网页 + App |
| AdGuard for iOS | Safari protection → Filters → Custom；DNS 走 DNS filters | Adblock、HOSTS | Safari + DNS 层 |
| AdGuard Home | 过滤器 → DNS 黑名单 → 添加订阅地址 | Adblock | 只有域名层 |
| 浏览器扩展 | 自定义过滤器 / 过滤器列表导入 | Adblock | 只有浏览器里 |

AdGuard Home 只读域名层，`##` 元素隐藏那部分在它那里没有意义；浏览器扩展只在浏览器里干活，App 内的广告看不到。桌面版和 Android 版才是完整覆盖面。

## 不用 AdGuard 的话

路由器上的 dnsmasq、AdAway 和各类 hosts 消费端用 DNS / HOSTS 两种格式，地址同样在[地址与格式](./feeds)页直接列出。Clash / mihomo、Surge、Quantumult X 三种 rule-set 格式收在同一页末尾的可展开分组里，各自怎么接见[其它客户端](./clients)。这些格式没有订阅协议，只能改配置或下文件，而且只到域名层。

## 订阅之后发生什么

<SubscribeFlow />

## 上面这些说法的出处

菜单名和限制条件都取自 AdGuard 官方知识库与版本日志，改版了以后可以照着核：

- Windows [高级设置](https://adguard.com/kb/adguard-for-windows/settings/app-settings/advanced-settings/)（DNS 拦截模式）、[过滤器编辑器](https://adguard.com/kb/adguard-for-windows/settings/app-settings/filter-editor/)
- Mac [Filters](https://adguard.com/kb/adguard-for-mac/features/filters/)
- iOS [Safari protection](https://adguard.com/kb/adguard-for-ios/features/safari-protection/)（内容拦截容器与上限）、[系统级过滤](https://adguard.com/kb/adguard-for-ios/solving-problems/system-wide-filtering/)（加 DNS 过滤器的步骤）、[免费与付费差别](https://adguard.com/kb/adguard-for-ios/features/free-vs-full/)

::: tip 数据从哪来
本站各页显示的行数、体积、构建版本都实时读自 [`latest.json`](https://github.com/Liu134921/FusionBlock/blob/main/latest.json)，由 CI 在每次构建结束时写入，不存在写死在页面里的过期数字。
:::
