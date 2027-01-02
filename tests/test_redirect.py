# -*- coding: utf-8 -*-
"""字节系 / B 站系规则按请求类型改空资源重定向的回归。"""
from fusionblock.redirect import convert_rules, is_eco_domain
from fusionblock.rules import Kind, Rule, parse_modifiers


def _rule(kind, domain, mods, raw):
    return Rule(kind=kind, domain=domain,
                modifiers=parse_modifiers('' if not mods else '$' + mods),
                raw=raw)


def test_plain_domain_expands_all_types():
    out = convert_rules([_rule(Kind.NET, 'p3-ad-sign.byteimg.com', '', '||p3-ad-sign.byteimg.com^')])
    raws = [r.raw for r in out]
    assert '||p3-ad-sign.byteimg.com^$media,redirect=noopmp4-1s' in raws
    assert '||p3-ad-sign.byteimg.com^$script,redirect=noopjs' in raws
    assert '||p3-ad-sign.byteimg.com^$xmlhttprequest,redirect=noopjson' in raws
    assert '||p3-ad-sign.byteimg.com^$image,redirect=1x1-transparent.gif' in raws
    assert '||p3-ad-sign.byteimg.com^$subdocument,redirect=noopframe' in raws
    assert all('$' in r.raw and r.raw.count('$') == 1 for r in out)
    assert len(out) == 10


def test_existing_type_gets_single_matching_redirect():
    out = convert_rules([_rule(Kind.PATH, 'hdslb.com', 'script',
                               '||hdslb.com/bfs/cm/cm-sdk/static/js/pc.js^$script')])
    assert [r.raw for r in out] == [
        '||hdslb.com/bfs/cm/cm-sdk/static/js/pc.js^$script,redirect=noopjs']


def test_negated_type_skips_that_type():
    out = convert_rules([_rule(Kind.PATH, 'api.bilibili.com', '~script',
                               '||api.bilibili.com/x/*/res/locs?$~script')])
    raws = [r.raw for r in out]
    assert len(raws) == 9
    assert not any('$script,' in x for x in raws)
    assert '||api.bilibili.com/x/*/res/locs?$xmlhttprequest,redirect=noopjson' in raws


def test_non_blocking_modifiers_are_left_alone():
    for raw, mods in [
        ('||bilibili.com^$removeparam=buvid', 'removeparam=buvid'),
        ('||hdslb.com/bfs/cm/cm-sdk/static/js/bili-collect.js^$empty', 'empty'),
        ('||data.bilibili.com^$badfilter', 'badfilter'),
    ]:
        r = _rule(Kind.NET if '^$' in raw else Kind.PATH,
                  raw.split('||', 1)[1].split('^', 1)[0].split('/', 1)[0], mods, raw)
        assert convert_rules([r])[0].raw == raw


def test_domain_modifier_with_pipe_stays_single_dollar():
    raw = '||p.pstatp.com/origin/$domain=pianba.tv|pianba.net'
    out = convert_rules([_rule(Kind.PATH, 'p.pstatp.com', '', raw)])
    assert len(out) == 10
    for r in out:
        assert r.raw.count('$') == 1
        assert r.raw.startswith('||p.pstatp.com/origin/$domain=pianba.tv|pianba.net,')


def test_extra_byte_bili_suffixes_and_wildcards():
    for d in ('amemv.com', 'log0-normal-lq.toutiaoapi.com', 'ad.zijieapi.com',
              'log3-applog.fqnovel.com', 'api-access.pangolin-sdk-toutiao2.com',
              'ads*-normal-lf.zijieapi.com', 'p*-ad-sign.byteimg.com',
              'data.bilibili.com'):
        assert is_eco_domain(d), d
    assert not is_eco_domain('billing.example.com')
    assert not is_eco_domain('notbilibili.com')
