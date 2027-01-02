# -*- coding: utf-8 -*-
"""Rust 核心与 Python 实现的产物必须逐字节一致。

二进制不存在（本地没编、CI 没编）就跳过，不拖累普通测试。
"""
import json
import subprocess
from pathlib import Path

import pytest

from fusionblock.cli import build_packages
from fusionblock.manifest import Manifest

CORE = Path(__file__).resolve().parent.parent / 'core' / 'target' / 'release' / 'fbcore'


@pytest.mark.skipif(not CORE.is_file(), reason='没编 Rust 核心')
def test_products_match(tmp_path):
    (tmp_path / 'tools').mkdir()
    (tmp_path / 'lists').mkdir()
    (tmp_path / 'lists' / 'a.txt').write_text(
        '||ads.example^\n||cdn.example^\n@@||ads.example^\n||img1.126.net^\n||p3-ad-sign.byteimg.com^\n',
        encoding='utf-8')
    (tmp_path / 'tools' / 'whitelist.txt').write_text('@@||keep.example^\n',
                                                      encoding='utf-8')
    data = {
        'schema_version': 2,
        'sources': {'a': {'url': 'https://example.com/a.txt', 'file': 'a.txt',
                          'group': '测试', 'min_bytes': 1}},
        'inputs': {'w': {'file': 'tools/whitelist.txt'}},
        'packages': {'Ads': {'title': 'FusionBlock Ads', 'desc': '测试包',
                             'sources': ['a', 'w'], 'check': True}},
    }
    (tmp_path / 'tools' / 'manifest.json').write_text(
        json.dumps(data, ensure_ascii=False), encoding='utf-8')
    man = Manifest.from_dict(data, root=tmp_path)
    build_packages(man, ['Ads'], '2026.12.13.0000')
    py_text = (tmp_path / 'FusionBlock-Ads.txt').read_text(encoding='utf-8')
    py_report = (tmp_path / 'reports' / 'FusionBlock-Ads-REPORT.txt').read_text(encoding='utf-8')

    subprocess.run([str(CORE), 'build', '--root', str(tmp_path),
                    '--manifest', str(tmp_path / 'tools' / 'manifest.json'),
                    '--stamp', '2026.12.13.0000', '--packages', 'Ads'],
                   check=True, stdout=subprocess.DEVNULL)
    rs_text = (tmp_path / 'FusionBlock-Ads.txt').read_text(encoding='utf-8')
    rs_report = (tmp_path / 'reports' / 'FusionBlock-Ads-REPORT.txt').read_text(encoding='utf-8')
    assert rs_text == py_text
    assert rs_report == py_report

    from fusionblock.latest import count_rules
    counted = subprocess.check_output(
        [str(CORE), 'count', str(tmp_path / 'FusionBlock-Ads.txt')], text=True)
    assert int(counted.split('\t', 1)[0]) == count_rules(tmp_path / 'FusionBlock-Ads.txt') == 14


@pytest.mark.skipif(not CORE.is_file(), reason='没编 Rust 核心')
def test_rust_audit_watch_matches_committed_report():
    root = CORE.resolve().parents[3]
    out = subprocess.check_output(
        [str(CORE), 'audit-watch', '--root', str(root)], text=True)
    assert out == (root / 'reports' / 'watch-audit.md').read_text(encoding='utf-8')
