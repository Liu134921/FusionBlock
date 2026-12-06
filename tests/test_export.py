# -*- coding: utf-8 -*-
"""跨格式导出（tools/export.py）的回归测试。

要点：只能导「纯域名拦截」，别的一律不许漏进 hosts / rule-set ——
`@@` 例外、`##` 元素隐藏、路径规则、通配符在目标格式里没有对应语义，
漏进去要么语法错、要么把拦截范围改掉。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import export as E

SAMPLE = """\
! Title: X
! ===== 例外规则 (2) =====
@@||keep.me^
||a.com^
||b.com^
||b.com^
||c.com/path^
##.ad-banner
||*.wild.com^
|https://d.com/x^$image
||e.com^$third-party

! ===== 元素隐藏 =====
! done
"""


def make_src(tmp_path):
    p = tmp_path / 'src.txt'
    p.write_text(SAMPLE, encoding='utf-8')
    return str(p)


def run(fmt, src, out, extra=()):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'export.py'),
                        '--format', fmt, '--in', src, '--out', out,
                        '--title', 'FusionBlock Test'] + list(extra),
                       capture_output=True, text=True, cwd=ROOT,
                       env=dict(os.environ, FB_STAMP='0.0.0000.0000'))
    return r


def body(path):
    with open(path, encoding='utf-8') as fh:
        return [l.rstrip('\n') for l in fh]


def test_collect_counts(tmp_path):
    domains, stat = E.collect(make_src(tmp_path))
    assert domains == {'a.com', 'b.com'}, '只该收下无修饰符的 ||纯域名^'
    assert stat['exception'] == 1 and stat['modified'] == 1 and stat['other'] == 4
    assert stat['domain'] == 3  # b.com 出现两次，集合里只留一条


def test_hosts_format(tmp_path):
    src, out = make_src(tmp_path), str(tmp_path / 'hosts')
    assert run('hosts', src, out).returncode == 0
    lines = body(out)
    assert lines[0].startswith('# ') and '来源 src.txt' in lines[1]
    rules = [l for l in lines if l and not l.startswith('#')]
    assert rules == ['0.0.0.0 a.com', '0.0.0.0 b.com']


def test_dnsmasq_format(tmp_path):
    src, out = make_src(tmp_path), str(tmp_path / 'dnsmasq.conf')
    assert run('dnsmasq', src, out).returncode == 0
    rules = [l for l in body(out) if l and not l.startswith('#')]
    assert rules == ['address=/a.com/#', 'address=/b.com/#'], \
        'dnsmasq 用 address=/域名/#，# 表示不给答案（NXDOMAIN），别写成固定 IP'


def test_clash_is_yaml_rule_provider(tmp_path):
    src, out = make_src(tmp_path), str(tmp_path / 'clash.yaml')
    assert run('clash', src, out).returncode == 0
    lines = body(out)
    assert 'payload:' in lines, 'mihomo rule-provider 要 payload 列表'
    rules = [l for l in lines if l.startswith('  - ')]
    assert rules == ['  - DOMAIN-SUFFIX,a.com,REJECT',
                     '  - DOMAIN-SUFFIX,b.com,REJECT']


def test_surge_and_qx_action_case(tmp_path):
    s, q = str(tmp_path / 'surge.list'), str(tmp_path / 'qx.list')
    src = make_src(tmp_path)
    assert run('surge', src, s).returncode == 0 and run('qx', src, q).returncode == 0
    sb, qb = body(s), body(q)
    assert sb[sb.index('[Rule]') + 1].endswith(',REJECT')
    assert qb[qb.index('[FILTER]') + 1].endswith(',reject')


def test_output_is_sorted_and_stable(tmp_path):
    src = make_src(tmp_path)
    first = str(tmp_path / 'a.list')
    second = str(tmp_path / 'b.list')
    run('surge', src, first)
    run('surge', src, second)
    assert body(first) == body(second), '同输入两次构建必须逐行一致，否则 diff 全是噪音'
    rules = [l for l in body(first) if l.startswith('DOMAIN-SUFFIX')]
    assert rules == sorted(rules, key=lambda l: l.split(',')[1])


def test_missing_source_fails_loudly(tmp_path):
    r = run('hosts', str(tmp_path / 'nope.txt'), str(tmp_path / 'out'))
    assert r.returncode != 0 and '找不到源产物' in r.stderr + r.stdout


def test_empty_source_fails_loudly(tmp_path):
    src = tmp_path / 'empty.txt'
    src.write_text('! 只有注释\n##.ad\n', encoding='utf-8')
    r = run('hosts', str(src), str(tmp_path / 'out'))
    assert r.returncode != 0 and '没解析出任何纯域名' in r.stderr + r.stdout
