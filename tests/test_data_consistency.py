# -*- coding: utf-8 -*-
"""仓库里已提交的产物、latest.json、检查报告和优化报告必须对得上。"""
import json
import re
from pathlib import Path

from fusionblock.check import counts_from_report
from fusionblock.latest import count_rules, stamp_of

ROOT = Path(__file__).resolve().parent.parent


def test_latest_matches_committed_products_and_reports():
    data = json.loads((ROOT / 'latest.json').read_text(encoding='utf-8'))
    manifest = json.loads((ROOT / 'tools' / 'manifest.json').read_text(encoding='utf-8'))
    names = list(manifest['packages'])

    assert set(data['files']) == set(names)
    assert set(data['check']) == set(names)
    for name in names:
        product = ROOT / ('FusionBlock-%s.txt' % name)
        assert product.is_file(), name
        text = product.read_text(encoding='utf-8', errors='ignore')
        assert data['version'] == stamp_of(product)
        assert data['files'][name]['rules'] == count_rules(product)
        assert data['files'][name]['mb'] == round(product.stat().st_size / 1048576, 2)

        check_report = ROOT / 'reports' / ('FusionBlock-%s-CHECK.txt' % name)
        assert counts_from_report(check_report) == data['check'][name]

        report = (ROOT / 'reports' / ('FusionBlock-%s-REPORT.txt' % name)).read_text(encoding='utf-8')
        assert '保留网络规则' in report
        m = re.search(r'实际有效条目 (\d+)（压缩后，与 latest\.json 一致）', report)
        assert m and int(m.group(1)) == data['files'][name]['rules']


def test_watch_audit_points_at_current_ads_product():
    audit = (ROOT / 'reports' / 'watch-audit.md').read_text(encoding='utf-8')
    assert 'FusionBlock-Ads-Neon-CHECK.txt' in audit
    assert 'FusionBlock-Ads-Neon.txt' in audit
    assert 'FusionBlock-Ads.txt' not in audit
    assert 'FusionBlock-Ads-CHECK.txt' not in audit