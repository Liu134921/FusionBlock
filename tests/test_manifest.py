# -*- coding: utf-8 -*-
"""manifest 一致性与校验测试。

「加源只改 manifest 一处」这条承诺现在有代码兜底：
加载时就校验引用、落盘名唯一、builder 合法，测试再确认真实 manifest 自洽。
"""
import subprocess
import sys

import pytest

from fusionblock.manifest import Manifest, ManifestError


def test_real_manifest_is_consistent():
    man = Manifest.load()
    assert set(man.packages) == {'Ads-Neon', 'Privacy-Neon', 'Phishing-Neon', 'Malware-Neon', 'Annoyance-Neon',
                             'Ads-Helium', 'Privacy-Helium', 'Phishing-Helium', 'Malware-Helium', 'Annoyance-Helium'}
    assert man.unused_sources() == []
    # 每个包的每个引用都能解析成路径
    for name in man.packages:
        assert man.package_inputs(name)
        assert man.out_name(name) == 'FusionBlock-%s.txt' % name


def base_dict():
    return {
        'sources': {
            'a': {'url': 'https://example.com/a.txt', 'file': 'a.txt'},
        },
        'inputs': {'w': {'file': 'tools/data/whitelist.txt'}},
        'packages': {
            'Ads': {'title': 'A', 'desc': 'd', 'sources': ['a', 'w']},
        },
    }


def test_unknown_source_reference_rejected():
    d = base_dict()
    d['packages']['Ads']['sources'] = ['nope']
    with pytest.raises(ManifestError, match='未知的源'):
        Manifest.from_dict(d)


def test_duplicate_output_file_rejected():
    d = base_dict()
    d['sources']['b'] = {'url': 'https://example.com/b.txt', 'file': 'a.txt'}
    with pytest.raises(ManifestError, match='落盘名相同'):
        Manifest.from_dict(d)


def test_package_without_sources_rejected():
    d = base_dict()
    d['packages']['Ads']['sources'] = []
    with pytest.raises(ManifestError, match='非空'):
        Manifest.from_dict(d)


def test_control_characters_rejected():
    d = base_dict()
    d['sources']['a']['file'] = 'a\tb.txt'
    with pytest.raises(ManifestError, match='制表符'):
        Manifest.from_dict(d)


def test_legacy_manifest_cli_still_works():
    root = __file__.rsplit('/tests/', 1)[0]
    r = subprocess.run([sys.executable, 'tools/manifest.py', 'packages'],
                       capture_output=True, text=True, cwd=root)
    assert r.returncode == 0, r.stderr
    assert r.stdout.split() == ['Ads-Neon', 'Privacy-Neon', 'Phishing-Neon', 'Malware-Neon', 'Annoyance-Neon',
                               'Ads-Helium', 'Privacy-Helium', 'Phishing-Helium', 'Malware-Helium', 'Annoyance-Helium']

    r = subprocess.run([sys.executable, 'tools/manifest.py', 'args', 'Ads-Neon'],
                       capture_output=True, text=True, cwd=root)
    assert r.returncode == 0, r.stderr
    lines = r.stdout.splitlines()
    assert lines[0] == '--in'
    assert '--name' in lines and 'FusionBlock-Ads-Neon.txt' in lines
