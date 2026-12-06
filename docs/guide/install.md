# 快速安装

按设备给按钮，六个客户端各一组编号步骤。`abp:subscribe` 不是只有手机才认：AdGuard for Android、AdGuard for Windows、AdGuard for iOS 和 AdGuard 浏览器扩展都明确写了会拦截订阅链接，只有 Mac 版的文档里没提这条，所以页面上同时留着「复制地址」的出口。

<OneClickAdd />

## 装哪几份

五份各管一段，取哪几份由你定。手写例外内置在主列表里，没有单独的白名单。每张卡片右下角的行数与体积实时读自最新构建。

<PackChips />

## 分平台安装

<InstallSteps />

### 各平台的差别

| 客户端 | 加订阅的位置 | `abp:` 一键 | 拦到哪 |
|---|---|---|---|
| AdGuard for Android | 设置 → 过滤器 → 自定义过滤器 | 拦截 | 网页 + App |
| AdGuard for Windows | 设置 → 应用设置 → 过滤器编辑器 → Custom | 需开「自动截取过滤器订阅 URL」 | 网页 + App |
| AdGuard for Mac | Filters 面板左下角的 + | 文档未提 | 网页 + App |
| AdGuard for iOS | Safari protection → Filters → Custom；DNS filters | 拦截 | Safari + DNS 层 |
| AdGuard Home | 过滤器 → DNS 黑名单 → 添加订阅地址 | 不适用 | 只有域名层 |
| 浏览器扩展 | 自定义过滤器 / 过滤器列表导入 | 拦截 | 只有浏览器里 |

AdGuard Home 只读域名层，`##` 元素隐藏那部分在它那里没有意义；浏览器扩展只在浏览器里干活，App 内的广告看不到。桌面版和 Android 版才是完整覆盖面。

## 不用 AdGuard 的话

Clash / mihomo、Surge、Quantumult X、hosts 有单独的域名层导出，见[其它客户端](./clients)。

## 订阅之后发生什么

<SubscribeFlow />

## 上面这些说法的出处

菜单名和限制条件都取自 AdGuard 官方知识库与版本日志，改版了以后可以照着核：

- Windows [高级设置](https://adguard.com/kb/adguard-for-windows/settings/app-settings/advanced-settings/)（「自动截取过滤器订阅 URL」）、[过滤器编辑器](https://adguard.com/kb/adguard-for-windows/settings/app-settings/filter-editor/)
- Mac [Filters](https://adguard.com/kb/adguard-for-mac/features/filters/)
- iOS [Safari protection](https://adguard.com/kb/adguard-for-ios/features/safari-protection/)（内容拦截容器与上限）、[系统级过滤](https://adguard.com/kb/adguard-for-ios/solving-problems/system-wide-filtering/)（加 DNS 过滤器的步骤）、[免费与付费差别](https://adguard.com/kb/adguard-for-ios/features/free-vs-full/)
- [Android](https://adguard.com/zh_cn/versions/android/release.html) / [iOS](https://adguard.com/zh_cn/versions/ios/release.html) / [扩展](https://adguard.com/zh_cn/versions/browser-extension/release.html) 版本日志里的 `abp:subscribe` 拦截记录

::: tip 数据从哪来
本站各页显示的行数、体积、构建版本都实时读自 [`latest.json`](https://github.com/Liu134921/FusionBlock/blob/main/latest.json)，由 CI 在每次构建结束时写入，不存在写死在页面里的过期数字。
:::
