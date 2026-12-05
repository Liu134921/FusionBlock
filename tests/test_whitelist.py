# -*- coding: utf-8 -*-
"""whitelist.py 测试。

白名单是七份产物里唯一"只放行不拦截"的那份，AGENTS.md 把这条列为硬约束，
现在由代码兜底：非注释行出现拦截规则就直接失败。
白名单只拼接 tools/data/ 下的手写例外文件，不再从上游捞 @@。
"""
import pytest

import whitelist as w


def build(tmp_path, bases, monkeypatch):
    paths = []
    for i, lines in enumerate(bases):
        p = tmp_path / ('base%d.txt' % i)
        p.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        paths.append(str(p))
    out = tmp_path / 'FusionBlock-Whitelist.txt'
    monkeypatch.setenv('FB_STAMP', '2026.12.05.1200')
    argv = ['whitelist.py', '--out', str(out)]
    for p in paths:
        argv += ['--base', p]
    monkeypatch.setattr('sys.argv', argv)
    w.main()
    return [l for l in out.read_text(encoding='utf-8').split('\n') if l]


HEADER = ['! Title: FusionBlock Whitelist', '! Version: 2026.11.01', '! Expires: 1 days']
CN_PROTECT = ['! 国内关键服务保护', '@@||gvideo.qpic.cn^', '@@||httpdns.music.163.com^']


def test_version_is_stamped_and_only_exceptions_survive(tmp_path, monkeypatch):
    lines = build(tmp_path, [HEADER, CN_PROTECT], monkeypatch)
    assert '! Version: 2026.12.05.1200' in lines
    rules = [l for l in lines if not l.startswith('!')]
    assert rules and all(l.startswith('@@') for l in rules), rules


def test_blocking_rule_in_base_fails_loudly(tmp_path, monkeypatch):
    # 兜底断言：手写例外文件里混进拦截规则，构建直接失败而不是静默丢弃
    with pytest.raises(SystemExit):
        build(tmp_path, [HEADER, CN_PROTECT + ['||ad.com^', 'ad.com##.banner']],
              monkeypatch)


def test_bases_are_concatenated_in_order(tmp_path, monkeypatch):
    lines = build(tmp_path, [HEADER, CN_PROTECT], monkeypatch)
    assert lines == ['! Title: FusionBlock Whitelist', '! Version: 2026.12.05.1200',
                     '! Expires: 1 days'] + CN_PROTECT


def test_dedupe_across_bases(tmp_path, monkeypatch):
    dup = ['! 说明', '@@||dup.com^']
    lines = build(tmp_path, [HEADER + ['! 说明'], dup, ['@@||dup.com^', '@@||a.com^']],
                  monkeypatch)
    assert lines.count('@@||dup.com^') == 1
    assert lines.count('! 说明') == 1
    assert len(lines) == len(set(lines))


def test_blocking_rule_in_base_fails_loudly(tmp_path, monkeypatch):
    with pytest.raises(SystemExit):
        build(tmp_path, [HEADER, ['||wxs.qq.com^']], monkeypatch)
