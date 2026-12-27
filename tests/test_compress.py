# -*- coding: utf-8 -*-
"""AdGuard $to 批量合并的等价性与边界测试。"""
from fusionblock.compress import compress_exception_lines, compress_network_lines
from fusionblock.cosmetic import merge_cosmetic
from fusionblock.optimize import optimize
from fusionblock.rules import parse_text


def build(text):
    parsed = parse_text(text)
    result = optimize(parsed)
    return parsed, result


def test_bare_domains_batch_to_to():
    parsed, result = build('||a.com^\n||b.com^\n||c.com^\n')
    assert compress_network_lines(parsed, result.kept) == ['*$to=a.com|b.com|c.com']


def test_badfilter_domain_kept_untouched():
    text = '||a.com^\n||b.com^\n||c.com^\n||a.com^$badfilter\n'
    parsed, result = build(text)
    out = compress_network_lines(parsed, result.kept)
    assert '||a.com^' in out
    assert '*$to=b.com|c.com' in out


def test_wildcard_and_ip_not_batched():
    text = '||*.wild.com^\n||1.2.3.4^\n||a.com^\n||b.com^\n'
    parsed, result = build(text)
    out = compress_network_lines(parsed, result.kept)
    assert '||*.wild.com^' in out
    assert '||1.2.3.4^' in out
    assert '*$to=a.com|b.com' in out


def test_exceptions_group_by_modifier():
    text = '||a.com^\n@@||x.com^\n@@||y.com^\n@@||x.com^$generichide\n@@||y.com^$generichide\n'
    parsed, _ = build(text)
    out = compress_exception_lines(parsed)
    assert '@@*$to=x.com|y.com' in out
    assert '@@*$to=x.com|y.com,generichide' in out


def test_exception_badfilter_not_batched():
    text = '||a.com^\n@@||x.com^\n@@||y.com^\n@@||x.com^$badfilter\n'
    parsed, _ = build(text)
    out = compress_exception_lines(parsed)
    assert '@@||x.com^' in out
    assert '@@||x.com^$badfilter' in out
    assert '@@||y.com^' in out
    assert not any(x.startswith('@@*$to=') for x in out)


def test_line_length_respects_maxlen():
    domains = ['d%04d.example.com' % i for i in range(1200)]
    text = ''.join('||%s^\n' % d for d in domains)
    parsed, result = build(text)
    out = compress_network_lines(parsed, result.kept)
    assert len(out) > 1
    assert all(len(x) <= 8000 for x in out)
    recovered = []
    for line in out:
        assert line.startswith('*$to=')
        recovered.extend(line[5:].split('|'))
    assert sorted(recovered) == sorted(domains)


def test_cosmetic_same_domain_selectors_merge():
    out, _ = merge_cosmetic(['a.com##.x', 'a.com##.y'])
    assert out == ['a.com##.x, .y']


def test_cosmetic_extended_selector_not_combined():
    lines = ['a.com##.x:style(display:none)', 'a.com##.y:style(display:block)']
    out, _ = merge_cosmetic(lines)
    assert out == sorted(lines)



def test_cosmetic_extended_remove_brace_not_combined():
    out, _ = merge_cosmetic([
        'a.com##.ext:has(> b) {remove:true;}',
        'a.com##.plain',
    ])
    assert 'a.com##.ext:has(> b) {remove:true;}' in out
    assert 'a.com##.plain' in out
    assert not any('remove:true;},' in x or 'remove:true;},' in x for x in out)


def test_effective_rule_count_expands_to(tmp_path):
    from fusionblock.latest import count_rules
    f = tmp_path / 'x.txt'
    f.write_text(
        '! comment\n'
        '*$to=a.com|b.com|c.com\n'
        '@@*$to=x.com|y.com,generichide\n'
        '||plain.com^\n'
        '##.ad\n',
        encoding='utf-8')
    assert count_rules(f) == 7
