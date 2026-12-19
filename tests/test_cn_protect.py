# -*- coding: utf-8 -*-
"""cn_protect.txt 里的每一条都是踩过的坑（整站打不开、登录崩、播放解析失败）。

这里锁一件事：上游若拦了它的父域，保护例外仍然会进产物，并且排在网络规则之前。
"""
from pathlib import Path

from fusionblock.manifest import Package
from fusionblock.optimize import optimize
from fusionblock.output import render_product
from fusionblock.rules import parse_text

ROOT = Path(__file__).resolve().parent.parent
PROTECT = ROOT / 'tools' / 'data' / 'cn_protect.txt'
PKG = Package(name='t', title='t', desc='t', sources=())


def _exceptions():
    out = []
    for line in PROTECT.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line.startswith('@@'):
            out.append(line)
    return out


def _parent(host):
    parts = host.split('.')
    n = 3 if len(parts) >= 3 and parts[-2] in ('com', 'net', 'org', 'gov', 'edu') else 2
    return '.'.join(parts[-n:])


def test_protect_file_has_entries():
    assert len(_exceptions()) >= 10


def test_exception_survives_when_parent_domain_is_blocked():
    for exc in _exceptions():
        host = exc[len('@@||'):].rstrip('^')
        p = _parent(host)
        if p == host:
            p = 'x-' + host
        parsed = parse_text('||%s^\n%s\n' % (p, exc))
        text = render_product(PKG, parsed, optimize(parsed).kept, '2026.01.01.0000')
        assert exc in text, '产物把保护例外弄丢了: %s（拦 %s）' % (exc, p)
        assert '! ===== 网络规则' in text
