# -*- coding: utf-8 -*-
"""跨列表去重：只删除 Ads 中纯混合源带来的安全类重复域名。"""
from fusionblock.dedupe import filter_ads, mixed_files, security_domains
from fusionblock.manifest import Manifest
from fusionblock.optimize import optimize
from fusionblock.rules import parse_files


def make_manifest(tmp_path):
    (tmp_path / 'tools').mkdir()
    (tmp_path / 'lists').mkdir()
    (tmp_path / 'lists' / 'ads.txt').write_text(
        '||adonly.com^\n||dual.com^\n', encoding='utf-8')
    (tmp_path / 'lists' / 'mixed.txt').write_text(
        '||bothmix.com^\n||dual.com^\n', encoding='utf-8')
    (tmp_path / 'lists' / 'phish.txt').write_text(
        '||bothmix.com^\n||dual.com^\n', encoding='utf-8')
    data = {
        'schema_version': 2,
        'sources': {
            'ad': {'url': 'https://example.com/ad', 'file': 'ads.txt', 'min_bytes': 1},
            'oisd_big': {'url': 'https://example.com/o', 'file': 'mixed.txt', 'min_bytes': 1},
            'ph': {'url': 'https://example.com/p', 'file': 'phish.txt', 'min_bytes': 1},
        },
        'packages': {
            'Ads': {'title': 'Ads', 'desc': '测试', 'sources': ['ad', 'oisd_big']},
            'Phishing': {'title': 'Phishing', 'desc': '测试', 'sources': ['ph']},
        },
    }
    return Manifest.from_dict(data, root=tmp_path)


def test_only_mixed_source_overlap_removed(tmp_path):
    man = make_manifest(tmp_path)
    parsed = parse_files(man.package_inputs('Ads'))
    result = optimize(parsed)
    sec = security_domains(man, 'Neon')
    assert sec == {'bothmix.com', 'dual.com'}
    kept, removed = filter_ads(parsed, result.kept, sec, mixed_files(man, 'Ads'))
    assert removed == 1
    assert sorted(r.domain for r in kept) == ['adonly.com', 'dual.com']


def test_dual_purpose_domain_kept_when_dedicated_ad_source_also_lists_it(tmp_path):
    man = make_manifest(tmp_path)
    parsed = parse_files(man.package_inputs('Ads'))
    result = optimize(parsed)
    sec = security_domains(man, 'Neon')
    kept, removed = filter_ads(parsed, result.kept, sec, mixed_files(man, 'Ads'))
    assert 'dual.com' in [r.domain for r in kept]
    assert removed == 1
