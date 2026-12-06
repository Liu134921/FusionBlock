# -*- coding: utf-8 -*-
"""manifest.json 一致性测试。

这一组测试顶替了旧 AGENTS.md「Critical Rule 2：加源要改两处，只改一处会导致源被拉下来
但不参与任何产物」——以前只能靠人记得，现在 CI 构建前的 pytest 直接挡住：
每个包引用的源必须在拉取清单里，每个声明的源必须真的进某个包。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def man(*args):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'manifest.py')]
                       + list(args), capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, '%s -> %s' % (args, r.stdout + r.stderr)
    return r.stdout.splitlines()


def m():
    with open(os.path.join(ROOT, 'tools', 'manifest.json'), encoding='utf-8') as fh:
        return json.load(fh)


def test_every_referenced_source_is_declared():
    d = m()
    known = set(d['sources']) | set(d['derived']) | set(d['inputs'])
    for pkg, p in d['packages'].items():
        for ref in p.get('sources', []) + p.get('exception_sources', []):
            assert ref in known, '包 %s 引用了未声明的源 %s' % (pkg, ref)


def test_no_source_is_fetched_but_unused():
    # 声明了却没进任何包 = 白拉，产物里看不到它
    assert man('unused') == []


def test_fetch_list_covers_every_package_input():
    d = m()
    fetched = set(man('files'))
    for pkg, p in d['packages'].items():
        argv = man('args', pkg)
        for arg in argv:
            if arg.startswith('lists/'):
                assert arg.split('/', 1)[1] in fetched, \
                    '%s 引用 %s，但 fetch_ci.sh 不会检查它是否拉到' % (pkg, arg)


def test_local_inputs_exist():
    for name, i in m()['inputs'].items():
        p = os.path.join(ROOT, i['file'])
        assert os.path.isfile(p) and os.path.getsize(p) > 0, '输入 %s (%s) 不存在' % (name, i['file'])
        with open(p, encoding='utf-8') as fh:
            assert fh.readline().startswith('!') or i['file'].endswith('cn_protect.txt')


def test_github_sources_use_the_mirror_prefix():
    # 硬编码裸 raw.githubusercontent.com 会让国内本地复现直接 000，绕过 mirror()
    for name, s in m()['sources'].items():
        assert not s['url'].startswith('https://raw.githubusercontent.com/'), \
            '%s 请写成 raw://... ，交给 fetch_ci.sh 的 mirror() 处理' % name


def test_url_table_shape():
    rows = [l.split('\t') for l in man('urls')]
    files = [r[2] for r in rows]
    assert len(files) == len(set(files)), '落盘文件名重复'
    for name, url, f, group in rows:
        assert url.startswith('https://'), '%s 的地址不是 https: %s' % (name, url)
        assert f.endswith('.txt') and '/' not in f
        assert group


def test_packages_metadata():
    names = man('packages')
    assert len(names) == len(set(names))
    for pkg in names:
        p = m()['packages'][pkg]
        out = man('out', pkg)
        assert out == ['FusionBlock-%s.txt' % pkg]
        if p.get('builder') == 'optimize':
            assert p['title'] and p['desc'], '%s 缺 title/desc，会写进产物头部' % pkg
            argv = man('args', pkg)
            assert argv[0] == '--in' and len(argv) > 4
        if p.get('check'):
            assert p.get('builder') == 'optimize', '%s 要体检就得是 optimize' % pkg


def test_hand_written_exceptions_feed_the_block_packages():
    """手写例外不再有独立产物，只能作为源喂进拦截包 —— 漏接就等于误杀修复发不出去。"""
    d = m()
    for name in ('whitelist', 'cn_protect'):
        assert name in d['inputs'], '缺少手写例外输入 %s' % name
        path = os.path.join(ROOT, d['inputs'][name]['file'])
        with open(path, encoding='utf-8') as fh:
            body = [l for l in fh if l.strip()]
        assert all(l.startswith(('!', '@@', '[')) for l in body), \
            '%s 里混进了拦截规则，手写例外只能是 @@' % name
        carriers = [p for p, v in d['packages'].items() if name in v.get('sources', [])]
        assert 'Ads' in carriers, '%s 没有进 Ads，误杀修复无处下发' % name


def test_retired_products_stay_retired():
    # FusionBlock-Whitelist.txt / FusionBlock-Extra-CN.txt 已下线，别再被构建出来
    d = m()
    assert set(d['packages']) == {'Ads', 'Privacy', 'Phishing', 'Annoyance', 'DNS'}
    for dead in ('FusionBlock-Whitelist.txt', 'FusionBlock-Extra-CN.txt'):
        assert not os.path.exists(os.path.join(ROOT, dead)), '%s 又出现了' % dead
    assert all(p.get('builder', 'optimize') == 'optimize' for p in d['packages'].values())


def test_exports_are_buildable():
    rows = [l.split('\t') for l in man('exports')]
    assert rows, 'manifest 里至少要声明一种跨格式导出'
    assert len(rows) == len({r[2] for r in rows}), '导出目标路径重复'
    products = {'FusionBlock-%s.txt' % p for p in man('packages')}
    for fmt, src, dest, title in rows:
        assert fmt in ('dnsmasq', 'hosts', 'clash', 'surge', 'qx'), 'export.py 不认识格式 %s' % fmt
        assert src in products, '导出源 %s 不是已声明的产物包' % src
        assert dest.startswith('exports/'), '导出文件统一放 exports/，别和订阅产物混在根目录'
        assert title


def test_three_format_families():
    """对外只讲三种格式：Adblock（产物本体）、DNS（dnsmasq）、HOSTS。

    文档站的分组顺序按这个排，导出段少了 dnsmasq / hosts 就对不上号。
    """
    fmts = {l.split('\t')[0] for l in man('exports')}
    assert {'dnsmasq', 'hosts'} <= fmts, 'DNS / HOSTS 两种格式必须各有导出'


def test_derived_recipes_reference_declared_source():
    d = m()
    for name, der in d['derived'].items():
        assert der['from'] in d['sources'], '%s 的输入源未声明' % name
        assert '$SRC' in der['shell'] and '$OUT' in der['shell']
