# -*- coding: utf-8 -*-
"""元素隐藏归并的等价性测试。

归并只允许做一件事：把「同一选择器散落在多个域」合成逗号列表。
AdGuard 里 `a.com,b.com##.x` 与两行拆开完全等价，域顺序无关。
反选行、通用规则、不同类型必须原样保留。
"""
from fusionblock.cosmetic import MAX_DOMAINS, merge_cosmetic


def merge(lines):
    return merge_cosmetic(lines)[0]


def test_same_selector_merges():
    assert merge(['b.com##.ad', 'a.com##.ad']) == ['a.com,b.com##.ad']


def test_different_selector_not_merged():
    assert merge(['a.com##.ad', 'b.com##.ads']) == ['a.com##.ad', 'b.com##.ads']


def test_types_not_mixed():
    out = merge(['a.com##.ad', 'b.com#@#.ad', 'a.com#%#//scriptlet("x")'])
    assert 'a.com##.ad' in out
    assert 'b.com#@#.ad' in out
    assert 'a.com#%#//scriptlet("x")' in out
    assert len(out) == 3


def test_negation_kept_verbatim():
    """带 ~ 反选的行不参与合并，否则反选的作用范围会变成整行。"""
    out = merge(['f.com,~g.com##.q', 'h.com##.q'])
    assert 'f.com,~g.com##.q' in out
    assert 'h.com##.q' in out
    assert len(out) == 2


def test_generic_rules_untouched():
    lines = ['##.globalad', '#@#.globalad']
    assert merge(lines) == sorted(lines)


def test_existing_multi_domain_is_split_and_remerged():
    """已写成逗号列表的行照常参与，避免重复累积。"""
    assert merge(['b.com,a.com##.x']) == ['a.com,b.com##.x']


def test_chunking_caps_line_length():
    doms = ['d%d.com' % i for i in range(MAX_DOMAINS + 5)]
    out = merge(['%s##.ad' % d for d in doms])
    assert len(out) == 2
    assert all(len(l.split('##')[0].split(',')) <= MAX_DOMAINS for l in out)


def test_idempotent():
    once = merge(['b.com##.ad', 'a.com##.ad', 'c.com##.x'])
    assert merge(once) == once

def test_selector_with_exception_not_combined():
    out = merge([
        'a.com##.keep',
        'a.com##.other',
        'a.com#@#.keep',
    ])
    assert 'a.com##.keep' in out
    assert 'a.com#@#.keep' in out
    assert 'a.com##.other' in out
    assert 'a.com##.keep, .other' not in out


def test_exception_selectors_not_combined():
    out = merge(['a.com##.x', 'a.com#@#.x', 'a.com#@#.y'])
    assert 'a.com#@#.x' in out
    assert 'a.com#@#.y' in out
    assert 'a.com#@#.x, .y' not in out


def test_generic_simple_selectors_merge():
    out = merge(['###ad', '##.banner', '##div.sponsor'])
    assert out == ['###ad, .banner, div.sponsor']


def test_generic_unsafe_selector_kept_alone():
    lines = ['##.ad', '##.fixed:has(> b) {remove:true;}', '##+js(x)']
    out = merge(lines)
    assert '##.ad' in out
    assert '##.fixed:has(> b) {remove:true;}' in out
    assert '##+js(x)' in out
    assert len(out) == 3


def test_domain_rule_covered_by_generic_is_removed():
    out = merge(['##.ad', 'a.com##.ad', 'b.com##.ad'])
    assert out == ['##.ad']


def test_generic_selector_with_exception_not_merged_or_deleted():
    out = merge(['##.ad', 'a.com##.ad', 'b.com#@#.ad'])
    assert '##.ad' in out
    assert 'a.com##.ad' in out
    assert 'b.com#@#.ad' in out
