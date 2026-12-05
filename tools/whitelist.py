#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 FusionBlock-Whitelist.txt。

白名单只做一件事：放行。内容 = tools/data/ 下各手写例外文件按顺序拼接
（通用白名单 + 国内服务实证保护），不捞任何上游的 @@ —— 各拦截列表自带的
例外（uBlock Unbreak、AdGuard / EasyList 内嵌）由 optimize.py 写进各自
列表的「例外规则」段，订阅哪份就带着哪份的例外，这里不再复制一份。

兜底断言：任何非注释行都必须是 @@ 开头，出现拦截规则就直接失败
（这是 AGENTS.md 里的硬约束）。
"""
import argparse
import os
import sys
from datetime import datetime, timezone, timedelta


def stamp():
    return os.environ.get('FB_STAMP') or datetime.now(
        timezone(timedelta(hours=8))).strftime('%Y.%m.%d.%H%M')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--base', action='append', required=True,
                    help='手写例外文件，可多次出现，按给定顺序拼接')
    a = ap.parse_args()

    lines = []
    for base in a.base:
        with open(base, encoding='utf-8', errors='ignore') as fh:
            lines += [l.rstrip('\n') for l in fh]
    lines = ['! Version: ' + stamp() if l.startswith('! Version: ') else l
             for l in lines]

    seen = set()
    out = []
    for line in lines:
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
