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


def count_lines(path: Path) -> int:
    with open(path, encoding='utf-8', errors='ignore') as fh:
        return sum(1 for _ in fh)


def count_rules(path: Path) -> int:
    """实际规则条数：去掉空行和 `!` 注释，保留 @@、##、#@# 等规则行。"""
    total = 0
    with open(path, encoding='utf-8', errors='ignore') as fh:
        for line in fh:
            text = line.strip()
            if text and not text.startswith('!'):
                total += 1
    return total


def collect(man: Manifest,
            check_counts: dict[str, dict[str, int]] | None = None) -> dict:
    root = man.root
    products = {name: man.out_path(name) for name in man.packages}
    missing = [p.name for p in products.values() if not p.is_file()]
    if missing:
        raise RuntimeError('latest.json: 缺产物 %s —— 先跑 python3 -m fusionblock build'
                           % ' '.join(missing))

    primary = 'Ads' if 'Ads' in products else next(iter(products))
    data: dict = {'version': stamp_of(products[primary]), 'files': {}, 'check': {}}
    for name, path in products.items():
        data['files'][name] = {'rules': count_rules(path),
                               'lines': count_lines(path),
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
          check_counts: dict[str, dict[str, int]] | None = None) -> dict:
    data = collect(man, check_counts)
    path = man.root / 'latest.json'
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    return data
