# -*- coding: utf-8 -*-
"""latest.json —— 最新构建摘要，供 README 徽章与文档站 /dev/report 读取。

包清单和体检范围全部来自 manifest，加产物不用改这里。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .check import counts_from_report
from .manifest import Manifest


def stamp_of(path: Path) -> str:
    with open(path, encoding='utf-8', errors='ignore') as fh:
        for line in fh:
            m = re.match(r'! Version: (.+)', line)
            if m:
                return m.group(1).strip()
    return ''


def count_rules(path: Path) -> int:
    """实际有效规则数：把 `*$to=` / `@@*$to=` 批量行展开后计数。

    普通规则一行算一条；注释和空行不算。
    """
    total = 0
    with open(path, encoding='utf-8', errors='ignore') as fh:
        for line in fh:
            text = line.strip()
            if not text or text.startswith('!'):
                continue
            if text.startswith('*$to='):
                total += sum(1 for x in text[5:].split('|') if x)
            elif text.startswith('@@*$to='):
                domains = text[7:].split(',', 1)[0]
                total += sum(1 for x in domains.split('|') if x)
            else:
                total += 1
    return total


def collect(man: Manifest,
            check_counts: dict[str, dict[str, int]] | None = None,
            rule_counts: dict[str, int] | None = None) -> dict:
    root = man.root
    products = {name: man.out_path(name) for name in man.packages}
    missing = [p.name for p in products.values() if not p.is_file()]
    if missing:
        raise RuntimeError('latest.json: 缺产物 %s —— 先跑 python3 -m fusionblock build'
                           % ' '.join(missing))

    primary = ('Ads-Neon' if 'Ads-Neon' in products else
               'Ads' if 'Ads' in products else next(iter(products)))
    data: dict = {'version': stamp_of(products[primary]), 'files': {}, 'check': {}}
    for name, path in products.items():
        rules = rule_counts.get(name) if rule_counts else None
        if not isinstance(rules, int) or rules <= 0:
            rules = count_rules(path)
        data['files'][name] = {'rules': rules,
                               'mb': round(path.stat().st_size / 1048576, 2)}

    for name in man.packages:
        if check_counts and name in check_counts:
            data['check'][name] = dict(check_counts[name])
            continue
        report = root / 'reports' / ('%s-CHECK.txt' % man.out_name(name).rsplit('.', 1)[0])
        if report.is_file():
            data['check'][name] = counts_from_report(report)

    return data


def write(man: Manifest,
          check_counts: dict[str, dict[str, int]] | None = None,
          rule_counts: dict[str, int] | None = None) -> dict:
    data = collect(man, check_counts, rule_counts)
    path = man.root / 'latest.json'
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    return data
