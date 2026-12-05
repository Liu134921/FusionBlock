# -*- coding: utf-8 -*-
"""optimize.py 等价化简语义与格式归一的回归测试。

等价化简是本项目的核心承诺（改前必读 AGENTS.md）：
  合并后 AdGuard 拦的东西一条不变，只是条目变少。
这里锁定两类行为：
  1. load() 的输入归一（hosts / 纯域名 / 通配符 / dnsmasq / 注释）
  2. optimize() 的删除判定（例外覆盖 / $important / 修饰符冗余 / 祖先覆盖 / 微信保护 / 危险宽泛）
"""
import importlib.util
import os
import tempfile
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    'optimize', os.path.join(HERE, '..', 'tools', 'optimize.py'))
opt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(opt)


def load_lines(text):
    fd = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8')
    fd.write(text)
    fd.close()
    try:
        return opt.load([fd.name])
    finally:
        os.unlink(fd.name)


def net_domains(net):
    return [d for k, d, m, l in net]


# ---------- load()：格式归一 ----------

def test_hosts_and_comment_skip():
    net, exc, cos, raw, st = load_lines(
        '0.0.0.0 a.com\n'
        '127.0.0.1 b.com #-> 行尾注释\n'
        '::1 localhost\n'
        '# 纯注释行\n'
        'Some Title Line\n')
    assert 'a.com' in net_domains(net)
    assert 'b.com' in net_domains(net)
    assert 'localhost' not in net_domains(net)      # 无点域丢弃
    assert raw == []                                # 注释/杂项不再落入未解析
    assert st['hosts归一'] == 2
    assert st['注释杂项'] == 2


def test_bare_wildcard_dnsmasq():
    net, exc, cos, raw, st = load_lines(
        'c.com\n'
        '*.d.com\n'
        'address=/e.com/f.com/\n'
        '1.2.3.4\n')
    assert net_domains(net) == ['c.com', 'd.com', 'e.com', 'f.com']
    assert st['域名归一'] == 1
    assert st['wildcard归一'] == 1
    assert st['dnsmasq归一'] == 2
    assert raw == ['1.2.3.4']                       # 非法形态保留，可人工审计


def test_rule_forms_unaffected():
    net, exc, cos, raw, st = load_lines(
        '||keep.com^$third-party\n'
        '@@||exc.com^\n'
        'a.com##.banner\n'
        '||path.com/x^$script\n')
    assert ('net', 'keep.com', '$third-party', '||keep.com^$third-party') in net
    paths = [t for t in net if t[0] == 'path']
    assert paths and paths[0][1] == 'path.com'
    assert exc and exc[0][0] == 'exc' and exc[0][1] == 'exc.com'
    assert cos == ['a.com##.banner']


def test_dedup_across_equivalent_forms():
    net, exc, cos, raw, st = load_lines('a.com\na.com\n||a.com^\n')
    assert net_domains(net) == ['a.com']            # 三种写法收敛成一条
    assert st['重复行'] == 2


# ---------- optimize()：删除判定语义 ----------

def run_opt(net, exc):
    out, st, samples = opt.optimize(net, exc)
    return out, st


def test_exception_override():
    net = [('net', 'a.com', '', '||a.com^')]
    exc = [('exc', 'a.com', '', '@@||a.com^')]
    out, st = run_opt(net, exc)
    assert out == []
    assert st['例外覆盖'] == 1


def test_important_survives_exception():
    net = [('net', 'b.com', 'important', '||b.com^$important')]
    exc = [('exc', 'b.com', '', '@@||b.com^')]
    out, st = run_opt(net, exc)
    assert out == ['||b.com^$important']            # $important 能盖过 @@，跳过例外覆盖


def test_exception_path_does_not_exempt_domain():
    net = [('net', 'a.com', '', '||a.com^')]
    exc = [('exc_path', 'a.com', '', '@@||a.com/path^')]
    out, st = run_opt(net, exc)
    assert out == ['||a.com^']                      # 路径例外不得当作域名例外


def test_ancestor_and_modifier_coverage():
    net = [
        ('net', 'a.com', '', '||a.com^'),
        ('net', 'x.a.com', '', '||x.a.com^'),                       # 祖先覆盖
        ('net', 'a.com', '$third-party', '||a.com^$third-party'),   # 修饰符冗余
    ]
    out, st = run_opt(net, [])
    assert out == ['||a.com^']
    assert st['祖先覆盖'] == 1
    assert st['修饰符冗余'] == 1


def test_weixin_protection_and_danger():
    net = [
        ('net', 'wxs.qq.com', '', '||wxs.qq.com^'),
        ('net', 'img.wxs.qq.com', '', '||img.wxs.qq.com^'),
        ('net', 'xyz', '', '||xyz^'),
        ('net', 'ok.com', '', '||ok.com^'),
    ]
    out, st = run_opt(net, [])
    assert out == ['||ok.com^']
    assert st['微信保护'] == 2
    assert st['危险宽泛'] == 1


def test_scriptlet_conversion():
    l = opt.convert_ublock('e.com##+js(acis, XMLHttpRequest)', Counter())
    assert 'abort-current-inline-script' in l
    assert opt.convert_ublock('e.com##+js(no-such-thing, x)', Counter()) == ''
    assert opt.convert_ublock('e.com##.plain-cosmetic', Counter()) == 'e.com##.plain-cosmetic'
