# -*- coding: utf-8 -*-
"""check_domains.py 判定语义测试。

体检报告里的三个小标题（严重 / 关注 / 已知功能域）同时是 latest.json 的解析锚点，
这里连 write_latest.py 的解析一起测，防止改了标题把徽章改成 null。
"""
import os

import pytest

import check_domains as cd
import write_latest as wl


@pytest.fixture
def rules(tmp_path):
    def make(*lines):
        p = tmp_path / 'FusionBlock-Test.txt'
        p.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        return str(p)
    return make


def test_only_plain_domain_rules_count_as_blocking_whole_domain(rules):
    plain, pathy = cd.load_rules(rules(
        '||a.com^',                      # 纯域名，拦 a.com 及所有子域
        '||b.com^$domain=x.com',         # 只在 x.com 生效，不算全局
        '||c.com/path^',                 # 路径规则
        '|https://d.com/e',             # URL 规则
        '0.0.0.0 e.com',                 # hosts 格式
        '@@||f.com^',                    # 例外，不拦
        'g.com##.banner',                # 元素隐藏，不参与体检
        '! comment',
    ))
    assert sorted(d for d, l in plain) == ['a.com', 'e.com']
    assert sorted(d for d, l in pathy) == ['b.com', 'c.com', 'd.com']


def test_severe_when_domain_itself_blocked(rules):
    p = rules('||qq.com^')
    out, _ = _run(cd, p)
    assert '整个域名被拦' in out
    assert '[QQ] im.qq.com' in out or '[QQ] qzone.qq.com' in out


def test_watch_vs_known_func_vs_minor(rules):
    p = rules(
        '||img1.126.net^',        # 子域被拦且不像广告 -> 关注
        '||clientlog.jd.com^',    # 日志网关特征 -> 已知功能域
        '||stat.tmall.com^',      # stat 前缀 -> 轻微
    )
    out, counts = _run(cd, p)
    assert counts['watch'] >= 1
    assert counts['known_func'] >= 1
    assert counts['severe'] == 0
    assert '只拦了广告类子域' in out


def _run(mod, path):
    import sys
    old = sys.argv
    sys.argv = ['check_domains.py', path]
    try:
        out = _capture(mod.main)
    finally:
        sys.argv = old
    report = path.rsplit('.', 1)[0] + '-CHECK.txt'
    assert os.path.isfile(report)
    return out, wl.check_counts(report)


def _capture(fn):
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn()
    return buf.getvalue()
