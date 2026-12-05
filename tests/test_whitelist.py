# -*- coding: utf-8 -*-
"""whitelist.py 测试。

白名单是七份产物里唯一"只放行不拦截"的那份，AGENTS.md 把这条列为硬约束，
现在由代码兜底：非注释行出现拦截规则就直接失败，而不是靠 CI 里的 grep 约定。
"""
import pytest

import whitelist as w


def build(tmp_path, base, blocks, monkeypatch):
    bp = tmp_path / 'base.txt'
    bp.write_text('\n'.join(base) + '\n', encoding='utf-8')
    paths = []
    for i, lines in enumerate(blocks):
        p = tmp_path / ('src%d.txt' % i)
        p.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        paths.append(str(p))
    out = tmp_path / 'FusionBlock-Whitelist.txt'
    monkeypatch.setenv('FB_STAMP', '2026.12.05.1200')
    monkeypatch.setattr('sys.argv', ['whitelist.py', '--out', str(out),
                                     '--base', str(bp), '--from'] + paths)
    w.main()
    return [l for l in out.read_text(encoding='utf-8').split('\n') if l]


HEADER = ['! Title: FusionBlock Whitelist', '! Version: 2026.11.01', '! Expires: 1 days']


def test_version_is_stamped_and_only_exceptions_survive(tmp_path, monkeypatch):
    lines = build(tmp_path, HEADER,
                  [['@@||ok.com^', '||ad.com^', 'ad.com##.banner', '@@||b.com^'],
                   ['@@||z.com^', '||blocked.org^']],
                  monkeypatch)
    assert '! Version: 2026.12.05.1200' in lines
    rules = [l for l in lines if not l.startswith('!')]
    assert all(l.startswith('@@') for l in rules), rules
    assert '@@||ok.com^' in rules and '@@||z.com^' in rules


def test_first_block_keeps_file_order_tail_is_sorted(tmp_path, monkeypatch):
    lines = build(tmp_path, HEADER,
                  [['@@||zulu.com^', '@@||alpha.com^'],
                   ['@@||mike.com^', '@@||bravo.com^']],
                  monkeypatch)
    rules = [l for l in lines if l.startswith('@@')]
    assert rules == ['@@||zulu.com^', '@@||alpha.com^', '@@||bravo.com^', '@@||mike.com^']


def test_dedupe_across_blocks(tmp_path, monkeypatch):
    lines = build(tmp_path, HEADER,
                  [['@@||dup.com^', '@@||a.com^'], ['@@||dup.com^', '@@||b.com^']],
                  monkeypatch)
    rules = [l for l in lines if l.startswith('@@')]
    assert rules.count('@@||dup.com^') == 1
    assert len(rules) == len(set(rules))


def test_blocking_rule_in_base_fails_loudly(tmp_path, monkeypatch):
    with pytest.raises(SystemExit):
        build(tmp_path, HEADER + ['||wxs.qq.com^'], [['@@||ok.com^']], monkeypatch)
