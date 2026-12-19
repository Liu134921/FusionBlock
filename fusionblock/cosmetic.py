# -*- coding: utf-8 -*-
"""元素隐藏规则归并：同一选择器散落在多个域上时合并成一行。

   a.com##.ad
   b.com##.ad   ->   a.com,b.com##.ad

等价性：AdGuard 的逗号列表就是「这些域上应用同一条规则」，与拆成多行完全等价，
域顺序无关。只做这一种归并，不碰网络规则，不做父子域推导（那是扩大范围）。

保守边界——以下一律不合并，宁可少省几行：
  * 带 `~` 反选的行（合并后反选的生效范围会变成整行，语义会变）；
  * 通用规则（左侧没有域）；
  * 单行域名数超过 MAX_DOMAINS（拆块，避免超长行拖慢引擎解析）；
  * 不同类型（`##` / `#@#` / `#%#` / `#$#` / `#?#`）不混，选择器不同不混。
"""
from __future__ import annotations

import re

# 左侧域 + 分隔符 + 右侧内容。分隔符形如 ## / #@# / #%# / #$# / #?# / #@%# 等。
SPLIT_RE = re.compile(r'^(?P<left>[^#]+?)(?P<sep>#@?[$?%]*#)(?P<right>.+)$')

MAX_DOMAINS = 40


def merge_cosmetic(lines: list[str]) -> tuple[list[str], dict[str, int]]:
    """返回 (归并后的行, 统计)。输入输出都保持稳定排序，方便 diff。"""
    groups: dict[tuple[str, str], set[str]] = {}
    passthrough: list[str] = []
    stats = {'in': len(lines), 'merged_groups': 0, 'saved': 0}

    for line in lines:
        s = line.strip()
        m = SPLIT_RE.match(s)
        if not m:
            passthrough.append(s)
            continue
        left, sep, right = m.group('left'), m.group('sep'), m.group('right')
        domains = [d.strip() for d in left.split(',') if d.strip()]
        if not domains or any(d.startswith('~') for d in domains) or not right:
            passthrough.append(s)
            continue
        groups.setdefault((sep, right), set()).update(d.lower() for d in domains)

    out: list[str] = []
    for (sep, right), doms in groups.items():
        ordered = sorted(doms)
        if len(ordered) > 1:
            stats['merged_groups'] += 1
            stats['saved'] += len(ordered) - 1
        for i in range(0, len(ordered), MAX_DOMAINS):
            chunk = ordered[i:i + MAX_DOMAINS]
            out.append('%s%s%s' % (','.join(chunk), sep, right))

    merged = sorted(set(out + passthrough))
    stats['out'] = len(merged)
    stats['saved'] = max(0, stats['in'] - stats['out'])
    return merged, stats
