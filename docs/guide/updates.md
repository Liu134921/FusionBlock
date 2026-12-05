# 更新机制

每八小时，自己重建。GitHub Actions 在北京时间 08:00 / 16:00 / 次日 00:00 各跑一次，把上游拉下来重新合并、化简、体检，然后提交。订阅地址不用改。

## 一次构建

```
fetch_ci.sh       → 按 tools/manifest.json 拉上游落到 lists/
optimize.py       → 各产物 + 构建报告
check_domains.py  → 关键服务体检
git commit        → 只在有 diff 时提交
```

每次构建会在 `reports/` 留下报告，写明合并掉多少重复、化简删了多少条、关键域名的体检结果。实测一次构建 24 秒跑完。

## 触发方式

定时（`schedule`）、手动（`workflow_dispatch`）和 push 三种触发——`tools/` 或工作流本身有改动推到 main 时自动重建验证，构建前会先跑规则单元测试（`tests/`）。

## 订阅端

地址不变，AdGuard 按列表头部声明的 `Expires: 7 days` 自己来取，不需要手动刷新。
