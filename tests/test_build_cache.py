# -*- coding: utf-8 -*-
"""无变更快速跳过：输入/产物一致才跳过，任何变化都回落完整构建。"""
import hashlib
import json
import os

from fusionblock.build_cache import try_fast_skip, save_state, DIGEST_NAME


def make_root(tmp_path):
    (tmp_path / 'tools').mkdir()
    (tmp_path / 'lists').mkdir()
    (tmp_path / 'reports').mkdir()
    (tmp_path / 'tools' / 'whitelist.txt').write_text('@@||keep.example^\n', encoding='utf-8')
    (tmp_path / 'lists' / 'a.txt').write_text('||ads.example^\n', encoding='utf-8')
    man = {
        'schema_version': 2,
        'sources': {'a': {'url': 'https://example.com/a.txt', 'file': 'a.txt'}},
        'inputs': {'w': {'file': 'tools/whitelist.txt'}},
        'packages': {'Ads': {'sources': ['a', 'w'], 'check': False}},
    }
    (tmp_path / 'tools' / 'manifest.json').write_text(json.dumps(man), encoding='utf-8')
    (tmp_path / 'FusionBlock-Ads.txt').write_text('product\n', encoding='utf-8')
    (tmp_path / 'reports' / 'FusionBlock-Ads-REPORT.txt').write_text('report\n', encoding='utf-8')
    (tmp_path / 'latest.json').write_text('{}\n', encoding='utf-8')
    return man


def test_skip_only_when_everything_matches(tmp_path):
    man = make_root(tmp_path)
    assert not try_fast_skip(tmp_path)          # 还没构建过

    save_state(tmp_path, man, 'X')
    assert try_fast_skip(tmp_path)

    # 输入文件被改（摘要文件没更新）：尺寸/时间对不上，必须重建
    p = tmp_path / 'lists' / 'a.txt'
    st = p.stat()
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 1))
    assert not try_fast_skip(tmp_path)

    # 上游内容变了并写了新摘要，但还没重新构建：sha 对不上，仍要重建
    p.write_text('||ads.example^\n||more.example^\n', encoding='utf-8')
    data = p.read_bytes()
    st = p.stat()
    digests = {'a.txt': {'sha256': hashlib.sha256(data).hexdigest(),
                         'size': st.st_size, 'mtime_ns': st.st_mtime_ns}}
    (tmp_path / 'lists' / DIGEST_NAME).write_text(json.dumps(digests), encoding='utf-8')
    assert not try_fast_skip(tmp_path)

    # 产物缺失也不能跳过
    save_state(tmp_path, man, 'X')
    assert try_fast_skip(tmp_path)
    (tmp_path / 'latest.json').unlink()
    assert not try_fast_skip(tmp_path)
