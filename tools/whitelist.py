#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 FusionBlock-Whitelist.txt。

白名单只做一件事：放行。内容 = tools/data/whitelist.txt 的头部 + 各上游自带的 @@ 例外。
取代原先写在 build.yml 里的 cp / grep / cat / awk / sed 五连管道，行为一致但加了兜底断言：
任何非注释行都必须是 @@ 开头，出现拦截规则就直接失败（这是 AGENTS.md 里的硬约束）。

例外分两块追加，顺序照旧：unbreak 按文件原序，其余源合并后按码位排序（等价于 LC_ALL=C sort -u，
不随 runner locale 变化）。
"""
import argparse
import os
import sys
from datetime import datetime, timezone, timedelta


def stamp():
    return os.environ.get('FB_STAMP') or datetime.now(
        timezone(timedelta(hours=8))).strftime('%Y.%m.%d.%H%M')


def collect_exceptions(path):
    with open(path, encoding='utf-8', errors='ignore') as fh:
        return [l.strip() for l in fh if l.startswith('@@')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--base', required=True, help='头部与手写例外')
    ap.add_argument('--from', dest='froms', nargs='+', required=True,
                    help='从中捞 @@ 的上游文件，第一个按原序追加，其余合并排序')
    a = ap.parse_args()

    with open(a.base, encoding='utf-8', errors='ignore') as fh:
        header = [l.rstrip('\n') for l in fh]
    head = stamp()
    header = ['! Version: ' + head if l.startswith('! Version: ') else l
              for l in header]

    blocks = [collect_exceptions(a.froms[0])]
    tail = []
    for f in a.froms[1:]:
        tail += collect_exceptions(f)
    blocks.append(sorted(set(tail)))

    seen = set()
    out = []
    for line in header + [l for b in blocks for l in b]:
        if line.strip() and line not in seen:
            seen.add(line)
            out.append(line)

    bad = [l for l in out if l and not l.startswith(('!', '@@', '['))]
    if bad:
        sys.exit('白名单里出现非例外规则，%d 条，例如：%s' % (len(bad), bad[:3]))

    with open(a.out, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(out) + '\n')
    print('写入: %s  (%.1f MB, %d 行, 例外 %d 条)'
          % (a.out, os.path.getsize(a.out) / 1048576, len(out),
             sum(1 for l in out if l.startswith('@@'))))


if __name__ == '__main__':
    main()
