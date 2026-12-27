# -*- coding: utf-8 -*-
"""把「关注」组里被拦的子域全量列出来，人工过一遍用。

用法：
    python3 tools/audit_watch.py            # 打到标准输出
    python3 tools/audit_watch.py > reports/watch-audit.md

为什么要有它：CHECK 报告每组只列 3 条样例（淘宝那组实际有 80 条），
只看报告无法判断“有没有把功能域名整域拦掉”。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / 'reports' / 'FusionBlock-Ads-Neon-CHECK.txt'
PRODUCT = ROOT / 'FusionBlock-Ads-Neon.txt'

# 看着像“功能入口”的子域关键词，人工重点看
SUSPECT = re.compile(
    r'(ipv\d|dns|img\d*|static|cdn|^api|api-|upload|download|login|sso|passport|'
    r'mail|map|pay|search|socket|push|assets|media|video|sdk)', re.I)

HEAD_RE = re.compile(r'\s+\[(.+?)\]\s+(\S+)\s+<-\s+(\d+)')
PROTECT = ROOT / 'tools' / 'data' / 'cn_protect.txt'
RULE_RE = re.compile(r'^\|\|([a-z0-9.\-*]+)\^')


def protected() -> set[str]:
    out = set()
    for line in PROTECT.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line.startswith('@@||'):
            out.add(line[4:].rstrip('^').lower())
    return out


def groups() -> list[tuple[str, str, int]]:
    out = []
    for line in CHECK.read_text(encoding='utf-8').splitlines():
        m = HEAD_RE.match(line)
        if m:
            out.append((m.group(1), m.group(2), int(m.group(3))))
    return out


def rules_under(domain: str, rules: list[str]) -> list[str]:
    hits = []
    for raw in rules:
        m = RULE_RE.match(raw)
        if not m:
            continue
        host = m.group(1)
        if '*' in host:
            # 通配规则按后缀算归属
            tail = host.split('*')[-1].lstrip('.')
            if tail == domain or tail.endswith('.' + domain):
                hits.append(raw)
            continue
        if host == domain or host.endswith('.' + domain):
            hits.append(raw)
    return hits


def load_rules() -> list[str]:
    """读出被拦截规则，并把 `*$to=a|b|...` 批量行展开成单域规则。"""
    rules = []
    for line in PRODUCT.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('!') or line.startswith('@@'):
            continue
        if '*$to=' in line:
            tail = line.split('$to=', 1)[1].split(',', 1)[0]
            for host in tail.split('|'):
                host = host.strip()
                if host:
                    rules.append('||%s^' % host)
        elif line.startswith('||'):
            rules.append(line)
    return rules


def main() -> int:
    rules = load_rules()
    prot = protected()
    gs = groups()
    print('# 「关注」组全量清单')
    print()
    print('来源：reports/FusionBlock-Ads-Neon-CHECK.txt 的 watch 段 + FusionBlock-Ads-Neon.txt 的域名规则。')
    print('每组给出被拦的全部子域。「嫌疑」列是名字看起来像功能入口、需要人工确认的那些。')
    print()
    print('判定标准（按顺序）：')
    print('1. 有 HTTP 响应（403/405/400/503 都算服务在）→ 功能入口，进 cn_protect；')
    print('2. 只有 CNAME 落点指向业务域（图片/邮件/视频 CDN）→ 记录但标“待实测”；')
    print('3. 名字含 ad/adx/log/track/stat 且域名属于广告投放体系 → 广告端点，不动；')
    print('4. 都没有 → 未判定，留在表里等下一轮。')
    print()
    print('| 品牌 | 域名 | 报告点名 | 实际被拦 | 已保护 | 嫌疑未判 |')
    print('|---|---|---|---|---|---|')
    detail = []
    total = 0
    for brand, domain, cnt in gs:
        subs = rules_under(domain, rules)
        total += len(subs)
        flagged = [s for s in subs if SUSPECT.search(s)]
        prot_in = [h for h in prot if h == domain or h.endswith('.' + domain)]
        print(f'| {brand} | `{domain}` | {cnt} | {len(subs)} | {len(prot_in)} | {len(flagged)} |')
        if flagged:
            detail.append((brand, domain, flagged))
    print()
    print(f'合计：被拦子域 {total}，已在保护里的 {sum(1 for h in prot if any(h == d or h.endswith("." + d) for _, d, _ in gs))}，'
          f'启发式嫌疑 {sum(len(f) for _, _, f in detail)}')
    print()
    print('## 需要人工确认的子域（已处理 = 已在 cn_protect 里）')
    print()
    for brand, domain, flagged in detail:
        print(f'### {brand} / `{domain}`')
        for r in flagged:
            host = r[2:].split('^')[0].lower()
            mark = '已处理' if host in prot else '未判定'
            print(f'- `{r}`  [{mark}]')
        print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
