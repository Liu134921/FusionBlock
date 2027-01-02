# -*- coding: utf-8 -*-
"""化简语义与输入归一的回归测试。

等价化简是本项目的核心承诺：
  合并后 AdGuard 拦的东西一条不变，只是条目变少。
锁定两类行为：
  1. Parser 的输入归一（hosts / 纯域名 / 通配符 / dnsmasq / 注释）
  2. optimize() 的删除判定（例外覆盖 / $important / 修饰符冗余 / 祖先覆盖 /
     微信保护 / 危险宽泛），以及判定顺序
"""
from collections import Counter

from fusionblock.optimize import merge_candidates, optimize
from fusionblock.rules import convert_ublock, parse_text


def domains(parsed):
    return [r.domain for r in parsed.net]


# ---------- Parser：格式归一 ----------

def test_hosts_and_comment_skip():
    p = parse_text('0.0.0.0 a.com\n'
                   '127.0.0.1 b.com #-> 行尾注释\n'
                   '::1 localhost\n'
                   '# 纯注释行\n'
                   'Some Title Line\n')
    assert domains(p) == ['a.com', 'b.com']
    assert p.raw == []                       # 注释/杂项不落入未解析
    assert p.stats['hosts归一'] == 2
    assert p.stats['注释杂项'] == 2


def test_bare_wildcard_dnsmasq():
    p = parse_text('c.com\n*.d.com\naddress=/e.com/f.com/\n')
    assert domains(p) == ['c.com', 'd.com', 'e.com', 'f.com']
    # 裸 IP 是合法规则，原样留着，不改写成域名
    p = parse_text('1.2.3.4\n')
    assert domains(p) == []
    assert p.raw == ['1.2.3.4']
    assert p.stats['域名归一'] == 0


def test_rule_forms_unaffected():
    p = parse_text('||keep.com^$third-party\n'
                   '@@||exc.com^\n'
                   'a.com##.banner\n'
                   '||path.com/x^$script\n')
    keep = p.net[0]
    assert (keep.domain, keep.modifiers, keep.raw) == (
        'keep.com', frozenset({'third-party'}), '||keep.com^$third-party')
    assert p.net_paths and p.net_paths[0].domain == 'path.com'
    assert p.exc and p.exc[0].domain == 'exc.com'
    assert p.cosmetic == ['a.com##.banner']


def test_dedup_across_equivalent_forms():
    p = parse_text('a.com\na.com\n||a.com^\n')
    assert domains(p) == ['a.com']           # 三种写法收敛成一条
    assert p.stats['重复行'] == 2


def test_http_prefixed_bare_domain_is_not_url_rule():
    # v3 遗留 bug：用前缀 'http' 判 URL，会把 httpdns.* 整批打进未解析
    p = parse_text('httpdns.bcelive.com\nhttpkafka.unityads.unity3d.com\n')
    assert domains(p) == ['httpdns.bcelive.com', 'httpkafka.unityads.unity3d.com']
    assert p.raw == []


def test_modifiers_are_exact_not_substring():
    p = parse_text('||a.com^$important\n||b.com^$notimportant\n')
    assert p.net[0].has('important')
    assert not p.net[1].has('important')


# ---------- optimize()：删除判定语义 ----------

def run(text):
    return optimize(parse_text(text))


def test_exception_override():
    res = run('||a.com^\n@@||a.com^\n')
    assert res.kept == []
    assert res.stats['例外覆盖'] == 1


def test_important_survives_exception():
    res = run('||b.com^$important\n@@||b.com^\n')
    assert [r.raw for r in res.kept] == ['||b.com^$important']


def test_exception_path_does_not_exempt_domain():
    res = run('||a.com^\n@@||a.com/path^\n')
    assert [r.raw for r in res.kept] == ['||a.com^']


def test_ancestor_and_modifier_coverage():
    res = run('||a.com^\n'
              '||x.a.com^\n'
              '||a.com^$third-party\n')
    assert [r.raw for r in res.kept] == ['||a.com^']
    assert res.stats['祖先覆盖'] == 1
    assert res.stats['修饰符冗余'] == 1


def test_weixin_protection_and_danger():
    res = run('||wxs.qq.com^\n'
              '||img.wxs.qq.com^\n'
              '||xyz^\n'
              '||ok.com^\n')
    assert [r.raw for r in res.kept] == ['||ok.com^']
    assert res.stats['微信保护'] == 2
    assert res.stats['危险宽泛'] == 1


def test_root_guard_drops_parent_only():
    """CDN 父域不许整域拦，但它的广告子域规则照留。

    有激进上游（GoodbyeAds）会写 `||alicdn.com^`，一拦淘宝天猫的商品图全挂。
    只删这一条整域规则，`||atanx.alicdn.com^` 这类子域规则不受影响。
    """
    res = run('||alicdn.com^\n'
              '||atanx.alicdn.com^\n'
              '||alicdn.com^$third-party\n'
              '||alicdn.com/ads/$domain=a.com\n')
    assert res.stats['父域保护'] == 1
    kept = [r.raw for r in res.kept]
    assert '||alicdn.com^' not in kept
    assert '||atanx.alicdn.com^' in kept          # 子域规则保留
    assert '||alicdn.com^$third-party' in kept    # 带修饰符的不是整域
    assert '||alicdn.com/ads/$domain=a.com' in kept


def test_merge_candidates_only_reports():
    lines = ''.join('||n%d.appsflyersdk.com^\n' % i for i in range(9))
    res = run(lines)
    assert len(res.kept) == 9                 # 不做父域合并
    assert res.merge_candidates[0][0] == 'appsflyersdk.com'
    assert res.merge_candidates[0][1] == 9


# ---------- scriptlet ----------

def test_scriptlet_conversion():
    st = Counter()
    l = convert_ublock('e.com##+js(acis, XMLHttpRequest)', st)
    assert 'abort-current-inline-script' in l
    assert convert_ublock('e.com##+js(no-such-thing, x)', st) == ''
    assert convert_ublock('e.com##.plain-cosmetic', st) == 'e.com##.plain-cosmetic'
    assert st['scriptlet转换'] == 1 and st['scriptlet未映射'] == 1


# ---------- 覆盖者必须是活着的规则（审查反例回归） ----------

def test_important_survives_when_bare_rule_exempted():
    """||x.com^ 被 @@ 删掉后，它的 $important 兄弟不能被"修饰符冗余"顺手删掉。"""
    p = parse_text('||x.com^\n||x.com^$important\n@@||x.com^\n')
    kept = [r.raw for r in optimize(p).kept]
    assert kept == ['||x.com^$important']


def test_scoped_danger_rule_kept():
    """带 $domain= 的限制规则删了没别人接管，不能当"危险宽泛"扔掉。"""
    p = parse_text('||xyz^\n||xyz^$third-party,popup,domain=multiup.io\n')
    kept = [r.raw for r in optimize(p).kept]
    assert '||xyz^$third-party,popup,domain=multiup.io' in kept
    assert '||xyz^' not in kept


def test_bare_danger_symbol_removed():
    p = parse_text('||*^\n||[::]^\n||ok.com^\n')
    kept = [r.raw for r in optimize(p).kept]
    assert kept == ['||ok.com^']


def test_path_rule_keeps_important_modifier():
    """路径规则上的 $important 解析不能丢，否则文档承诺的"$important 保留"失效。"""
    p = parse_text('||speedtest.net^*/speedtest-config.php?x=$replace=/a/b/,important\n')
    rule = p.net[0]
    assert rule.has('important')


def test_path_rule_redundant_under_same_domain_block():
    p = parse_text('||a.com^\n'
                   '||a.com/ad.js\n'
                   '||a.com/ad.js$script\n'
                   '||a.com/ad.js$third-party,domain=x.com\n')
    res = optimize(p)
    assert [r.raw for r in res.kept] == ['||a.com^']
    assert res.stats['路径冗余'] == 3


def test_important_and_response_modifying_path_rules_survive_domain_block():
    p = parse_text('||a.com^\n'
                   '||a.com/ad.js$important\n'
                   '||a.com/ad.js$redirect=noopjs\n'
                   '||a.com/ad.js$removeparam=x\n')
    kept = [r.raw for r in optimize(p).kept]
    assert '||a.com^' in kept
    assert '||a.com/ad.js$important' in kept
    assert '||a.com/ad.js$redirect=noopjs' in kept
    assert '||a.com/ad.js$removeparam=x' in kept
