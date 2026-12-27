# -*- coding: utf-8 -*-
"""端到端：临时仓库里跑 build -> check -> latest。

这条测试锁的是「纯 Python 一条命令出全套产物」的编排，不碰网络。
"""
import json

from fusionblock import latest
from fusionblock.cli import build_packages, run_checks
from fusionblock.fetch import Source, _looks_like_rules, _validate
from fusionblock.manifest import Manifest


def make_repo(tmp_path):
    (tmp_path / 'tools').mkdir()
    (tmp_path / 'lists').mkdir()
    (tmp_path / 'lists' / 'a.txt').write_text(
        '||ads.example^\n'
        '||cdn.example^\n'
        '@@||ads.example^\n'
        '||img1.126.net^\n',
        encoding='utf-8')
    (tmp_path / 'tools' / 'whitelist.txt').write_text(
        '@@||keep.example^\n', encoding='utf-8')

    d = {
        'schema_version': 2,
        'sources': {
            'a': {'url': 'https://example.com/a.txt', 'file': 'a.txt',
                  'group': '测试', 'min_bytes': 1},
        },
        'inputs': {
            'w': {'file': 'tools/whitelist.txt'},
        },
        'packages': {
            'Ads': {'title': 'FusionBlock Ads', 'desc': '测试包',
                    'sources': ['a', 'w'], 'check': True},
        },
    }
    return Manifest.from_dict(d, root=tmp_path)


def test_full_pipeline(tmp_path, capsys):
    man = make_repo(tmp_path)

    outcomes, errors = build_packages(man, ['Ads'], '2026.12.13.0000')
    assert errors == []
    assert outcomes['Ads']['net'] == 2          # ads.example 被 @@ 豁免
    product = tmp_path / 'FusionBlock-Ads.txt'
    text = product.read_text(encoding='utf-8')
    assert '! Version: 2026.12.13.0000' in text
    assert '@@*$to=ads.example|keep.example' in text
    assert '*$to=cdn.example|img1.126.net' in text
    assert (tmp_path / 'reports' / 'FusionBlock-Ads-REPORT.txt').is_file()

    counts = run_checks(man)
    assert counts['Ads']['severe'] == 0
    assert counts['Ads']['watch'] >= 1
    report_text = (tmp_path / 'reports' / 'FusionBlock-Ads-REPORT.txt').read_text(encoding='utf-8')
    assert '保留网络规则' in report_text
    assert '实际有效条目 4（压缩后，与 latest.json 一致）' in report_text
    assert (tmp_path / 'reports' / 'FusionBlock-Ads-CHECK.txt').is_file()

    data = latest.write(man, counts)
    assert data['version'] == '2026.12.13.0000'
    assert data['files']['Ads']['rules'] == 4
    assert 'lines' not in data['files']['Ads']
    assert data['check']['Ads']['watch'] >= 1
    assert 'exports' not in data
    on_disk = json.loads((tmp_path / 'latest.json').read_text(encoding='utf-8'))
    assert on_disk['version'] == data['version']


def test_dry_run_writes_nothing(tmp_path, capsys):
    man = make_repo(tmp_path)
    outcomes, errors = build_packages(man, ['Ads'], 'X', dry=True)
    assert outcomes == {} and errors == []
    assert not (tmp_path / 'FusionBlock-Ads.txt').exists()
    assert not (tmp_path / 'reports').exists()


def test_missing_input_is_reported(tmp_path):
    man = make_repo(tmp_path)
    (tmp_path / 'lists' / 'a.txt').unlink()
    outcomes, errors = build_packages(man, ['Ads'], 'X')
    assert outcomes == {}
    assert errors and '缺输入' in errors[0]


# ---------- 拉取内容校验 ----------

def test_looks_like_rules():
    assert _looks_like_rules(
        b'! Title: x\n||a.com^\n||b.com^\n0.0.0.0 c.com\n')[0]
    ok, why = _looks_like_rules(b'<!DOCTYPE html><html><body>404</body></html>')
    assert not ok and 'HTML' in why


def test_min_bytes_and_empty_content():
    src = Source(name='a', url='https://example.com/a', file='a.txt', min_bytes=100)
    ok, why = _validate(b'||a.com^\n' * 2, src)
    assert not ok and '体积' in why
    src2 = Source(name='a', url='https://example.com/a', file='a.txt', min_bytes=10)
    ok, why = _validate(b'||a.com^\n||b.com^\n||c.com^\n||d.com^\n||e.com^\n', src2)
    assert ok, why
