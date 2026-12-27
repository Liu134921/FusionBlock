# -*- coding: utf-8 -*-
"""产物与报告的原子写入。

产物文件名和位置是对外契约，永远在仓库根目录；这里只负责内容格式与原子落盘，
路径由调用方（cli）决定。
"""
from __future__ import annotations

import os
from pathlib import Path

from .compress import compress_exception_lines, compress_network_lines
from .manifest import Package
from .rules import Parsed, Rule

HEADER = [
    '! Expires: 7 days',
    '! Homepage: https://fusionblock.gravlens.zh.kg/',
    '! Issues: https://github.com/Liu134921/FusionBlock/issues',
    '! License: 脚本 MIT，规则版权归各上游作者',
]


def _unique(lines) -> list[str]:
    return sorted(set(lines))


def render_product(pkg: Package, parsed: Parsed, kept: list[Rule], stamp: str) -> str:
    exc = compress_exception_lines(parsed)
    net = compress_network_lines(parsed, kept)
    cos = _unique(parsed.cosmetic)
    raw = _unique(parsed.raw)

    lines = ['! Title: ' + pkg.title,
             '! Description: ' + pkg.desc,
             '! Version: ' + stamp,
             HEADER[0],
             HEADER[1],
             HEADER[2],
             HEADER[3],
             '',
             '! ===== 例外规则 (%d) =====' % len(exc), '']
    lines += exc
    lines += ['', '! ===== 网络规则 (%d) =====' % len(net), '']
    lines += net
    if cos:
        lines += ['', '! ===== 元素隐藏 (%d) =====' % len(cos), '']
        lines += cos
    if raw:
        lines += ['', '! ===== 原样保留 (%d) =====' % len(raw), '']
        lines += raw
    return '\n'.join(lines) + '\n'


def atomic_write(path: Path | str, text: str) -> None:
    """先写同目录临时文件再 replace：CI 中断不会留下半份列表。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name('.%s.part' % path.name)
    with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)
    os.replace(tmp, path)
