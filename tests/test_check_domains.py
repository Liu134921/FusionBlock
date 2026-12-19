# -*- coding: utf-8 -*-
"""体检判定语义测试。

报告里的三个小标题（严重 / 关注 / 已知功能域）同时是 latest.json 的解析锚点，
这里连 counts_from_report 一起测，防止改了标题把徽章改成 null。
"""
from fusionblock.check import check_file, counts_from_report
from fusionblock.rules import Kind, parse_text


def write(tmp_path, *lines):
    p = tmp_path / 'FusionBlock-Test.txt'
    p.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return p


def test_only_plain_domain_rules_count_as_blocking_whole_domain():
    p = parse_text('||a.com^\n'
                   '||b.com^$domain=x.com\n'
                   '||c.com/path^\n'
                   '|https://d.com/e\n'
                   '0.0.0.0 e.com\n'
                   '@@||f.com^\n'
                   'g.com##.banner\n'
                   '! comment\n')
    plain = [r for r in p.net
             if r.kind is Kind.NET and not r.has_prefix('domain=')]
    assert sorted(r.domain for r in plain) == ['a.com', 'e.com']
    assert sorted(r.domain for r in p.net_paths) == ['c.com', 'd.com']


def test_severe_when_domain_itself_blocked(tmp_path):
    product = write(tmp_path, '||qq.com^')
    res, text = check_file(product, tmp_path / 'CHECK.txt')
    assert '整个域名被拦' in text
    assert res.counts()['severe'] >= 1
    assert '[QQ] im.qq.com' in text or '[QQ] qzone.qq.com' in text


def test_watch_vs_known_func_vs_minor(tmp_path):
    product = write(tmp_path,
                    '||img1.126.net^',        # 子域被拦且不像广告 -> 关注
                    '||clientlog.jd.com^',    # 日志网关特征 -> 已知功能域
                    '||stat.tmall.com^')       # stat 前缀 -> 轻微
    res, text = check_file(product, tmp_path / 'CHECK.txt')
    counts = res.counts()
    assert counts['watch'] >= 1
    assert counts['known_func'] >= 1
    assert counts['severe'] == 0
    assert '只拦了广告类子域' in text


def test_report_counts_anchor_survives(tmp_path):
    product = write(tmp_path, '||img1.126.net^')
    check_file(product, tmp_path / 'FusionBlock-Test-CHECK.txt')
    counts = counts_from_report(tmp_path / 'FusionBlock-Test-CHECK.txt')
    assert counts['severe'] == 0
    assert counts['watch'] == 1
    assert counts['known_func'] == 0


def test_login_entrypoints_are_watched(tmp_path):
    product = write(tmp_path, '||login.bytedance.com^', '||login.alibaba.com^')
    res, text = check_file(product, tmp_path / 'CHECK.txt')
    assert res.counts()['severe'] == 2
    assert '[字节登录] login.bytedance.com' in text
    assert '[阿里登录] login.alibaba.com' in text
