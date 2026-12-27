# -*- coding: utf-8 -*-
"""Helium 的取舍逻辑：每份 Normal 各有一份对应的 Helium，只留域名层。"""
from fusionblock.helium import _is_adword_domain, build_helium
from fusionblock.rules import Kind, Parsed, Rule

ADS = frozenset({'a.txt'})


def _parsed(domains: dict[str, int], pathes: list[str] | None = None) -> Parsed:
    """domains: 域名 -> 被几个源声明；pathes: 要顺带塞进去的路径规则域名。"""
    p = Parsed()
    for dom, n in domains.items():
        p.net.append(Rule(Kind.NET, dom, frozenset(), '||%s^' % dom, 'a.txt'))
        # a.txt 属于 Ads；n 就是「被几个源同时声明」
        p.domain_sources[dom] = {'a.txt'} | {'src%d.txt' % i for i in range(1, n)}
    for dom in pathes or []:
        p.net.append(Rule(Kind.PATH, dom, frozenset(), '||%s/ad^' % dom, 'a.txt'))
    p.exc.append(Rule(Kind.EXC, 'keep.com', frozenset(), '@@||keep.com^', 'w.txt'))
    return p


def test_consensus_threshold():
    p = _parsed({'a.com': 3, 'b.com': 2})
    out, st = build_helium(p, ADS)
    doms = {r.domain for r in out.net}
    assert 'a.com' in doms
    assert 'b.com' not in doms
    assert st['跨源共识'] == 1


def test_adword_label_kept_alone():
    # 只有一个源，但名字整段就是 sdk / ads，仍算广告基础设施
    p = _parsed({'umeng.com': 1, 'sdk.foo.cn': 1, 'goodads.com': 1})
    out, _ = build_helium(p, ADS)
    doms = {r.domain for r in out.net}
    assert 'sdk.foo.cn' in doms
    assert 'umeng.com' not in doms      # 不是整段广告词
    assert 'goodads.com' not in doms    # label 是 goodads，不是 ads


def test_path_rules_dropped():
    p = _parsed({'x.com': 3}, pathes=['pathy.com'])
    out, _ = build_helium(p, ADS)
    assert all(r.kind is Kind.NET for r in out.net)
    assert 'pathy.com' not in {r.domain for r in out.net}


def test_ancestor_absorbed():
    p = _parsed({'ex.com': 3, 'ad.ex.com': 3})
    out, st = build_helium(p, ADS)
    doms = {r.domain for r in out.net}
    assert 'ex.com' in doms and 'ad.ex.com' not in doms
    assert st['祖先覆盖'] == 1


def test_exceptions_all_kept():
    p = _parsed({'ex.com': 3})
    out, _ = build_helium(p, ADS)
    assert [r.domain for r in out.exc] == ['keep.com']


def test_adword_helper():
    assert _is_adword_domain('ads.example.com')
    assert _is_adword_domain('track.foo.net')
    assert not _is_adword_domain('goodads.com')
    assert not _is_adword_domain('example.com')


def test_other_package_domains_kept_without_consensus():
    """Privacy / Phishing 这类专用源只有一个上游，不能被共识门槛砍掉。"""
    p = Parsed()
    p.net.append(Rule(Kind.NET, 'tracker.example.net', frozenset(), '||tracker.example.net^', 'ep.txt'))
    p.domain_sources['tracker.example.net'] = {'ep.txt'}
    out, st = build_helium(p, ADS)
    assert [r.domain for r in out.net] == ['tracker.example.net']
    assert st['专用源域名'] == 1


def test_no_ad_sources_keeps_all_domains():
    """ad_sources=None：这份 Helium 对应专用源，域名层全留、不做共识门槛。"""
    p = _parsed({'one.com': 1, 'two.com': 2})
    p.domain_sources['one.com'] = {'ep.txt'}
    p.domain_sources['two.com'] = {'ep.txt'}
    out, st = build_helium(p, None)
    assert {r.domain for r in out.net} == {'one.com', 'two.com'}
    assert st['跨源共识'] == 0


def test_all_modifier_counts_as_plain_domain():
    """$all 等价于不带修饰符：malware-filter 整份都是 ||x^$all。"""
    p = Parsed()
    p.net.append(Rule(Kind.NET, 'phish.example', frozenset({'all'}),
                      '||phish.example^$all', 'phish.txt'))
    p.domain_sources['phish.example'] = {'phish.txt'}
    out, _ = build_helium(p, None)
    assert [r.domain for r in out.net] == ['phish.example']


def test_generic_cosmetic_kept_only_when_asked():
    p = _parsed({'ex.com': 3})
    p.cosmetic = ['##.cookie-banner', 'example.com##.ad', '#@#div.popup']
    out, st = build_helium(p, ADS)                 # 默认：元素隐藏全不出
    assert out.cosmetic == []
    out, st = build_helium(p, None, generic_cosmetic=True)
    assert out.cosmetic == ['##.cookie-banner', '#@#div.popup']
    assert st['通用元素隐藏'] == 2