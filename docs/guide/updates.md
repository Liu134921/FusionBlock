# 更新机制

每八小时，自己重建。GitHub Actions 在北京时间 08:00 / 16:00 / 次日 00:00 各跑一次，把上游拉下来重新合并、化简、体检，然后提交。订阅地址不用改。

## 一次构建

```
fetch_ci.sh       → 22 份上游落到 lists/
optimize.py       → 各产物 + 构建报告
check_domains.py  → 42 个关键域名体检
git commit        → 只在有 diff 时提交
```

每次构建会在 `reports/` 留下报告，写明合并掉多少重复、化简删了多少条、关键域名的体检结果。实测一次构建 24 秒跑完。

## 触发方式

只配了定时（`schedule`）和手动（`workflow_dispatch`），**没有 push 触发**。改完 `tools/` 要去 Actions 页面点一次 Run workflow 才会验证。

## 订阅端

地址不变，AdGuard 按列表头部声明的 `Expires: 7 days` 自己来取，不需要手动刷新。
