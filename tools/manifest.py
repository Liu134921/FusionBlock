#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools/manifest.json 的查询接口。

fetch_ci.sh（拉上游）和 build.sh（出产物）都通过这里取数，
所以「加一个源」只需要改 manifest.json 一处 —— 拉取、缺失检查、进哪个包，全部自动推导。

子命令（输出一律供 shell 消费）：
  urls              待下载源：name<TAB>url<TAB>file<TAB>分组，按 manifest 顺序
  derived           预处理源：name<TAB>file<TAB>src路径<TAB>shell 命令
  files             缺失检查清单：任何产物包都会用到的 lists/ 文件名（自动推导，勿手写）
  unused            定义了但没进任何包的源（= 白拉，CI 不会用它）
  packages [build]  包名，可按 builder 过滤
  builder PKG       该包的构建方式
  args PKG          optimize.py 的参数，一行一个（不含 --outdir）
  out PKG           该包的产物文件名
  exports           跨格式导出：format<TAB>源产物<TAB>目标路径<TAB>标题
  check             需要跑体检的包名
  note              打印已失效源备忘
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, 'tools', 'manifest.json')
RAW = 'https://raw.githubusercontent.com/'
LISTS = 'lists'


def emit(argv):
    """一行一个参数，供 build.sh 用 mapfile 读成数组 —— 不经过 eval，desc 里的空格安全。"""
    for a in argv:
        if '\n' in a:
            sys.exit('manifest.json: 参数不能含换行: %r' % a[:40])
        print(a)


def load():
    with open(MANIFEST, encoding='utf-8') as fh:
        return json.load(fh)


def out_name(pkg):
    return 'FusionBlock-%s.txt' % pkg


def resolve(man, ref, for_pkg):
    """源名 / 输入名 -> 实际文件路径。"""
    if ref in man['sources']:
        return os.path.join(LISTS, man['sources'][ref]['file'])
    if ref in man['derived']:
        return os.path.join(LISTS, man['derived'][ref]['file'])
    if ref in man['inputs']:
        return man['inputs'][ref]['file']
    sys.exit('manifest.json: 包 %s 引用了未知的源 "%s"' % (for_pkg, ref))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'packages'
    man = load()
    srcs, der, pkgs = man['sources'], man['derived'], man['packages']

    if cmd == 'urls':
        for name, s in srcs.items():
            url = s['url']
            if url.startswith('raw://'):
                url = RAW + url[6:]
            print('%s\t%s\t%s\t%s' % (name, url, s['file'], s.get('group', '未分组')))

    elif cmd == 'derived':
        for name, d in der.items():
            print('%s\t%s\t%s\t%s' % (name, d['file'],
                                      os.path.join(LISTS, srcs[d['from']]['file']),
                                      d['shell']))

    elif cmd == 'files':
        need = set()
        for p in pkgs.values():
            for ref in p.get('sources', []) + p.get('exception_sources', []):
                if ref in srcs:
                    need.add(srcs[ref]['file'])
                elif ref in der:
                    need.add(der[ref]['file'])
        for f in sorted(need):
            print(f)

    elif cmd == 'unused':
        used = set()
        for p in pkgs.values():
            used.update(p.get('sources', []) + p.get('exception_sources', []))
            if 'base' in p:
                used.add(p['base'])
        for ref in used:
            if ref not in srcs and ref not in der and ref not in man['inputs']:
                sys.exit('manifest.json: 包引用了不存在的源 "%s"' % ref)
        for name in srcs:
            if name not in used and srcs[name].get('required', True):
                print(name)

    elif cmd == 'packages':
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for name, p in pkgs.items():
            if want is None or p.get('builder') == want:
                print(name)

    elif cmd == 'args':
        pkg = sys.argv[2]
        p = pkgs[pkg]
        argv = ['--in'] + [resolve(man, r, pkg) for r in p['sources']]
        argv += ['--name', out_name(pkg), '--title', p['title'], '--desc', p['desc']]
        emit(argv)

    elif cmd == 'exports':
        for name, e in man.get('exports', {}).items():
            if e['from'] not in pkgs:
                sys.exit('manifest.json: 导出 %s 引用了不存在的产物包 %s' % (name, e['from']))
            if e['format'] not in ('dnsmasq', 'hosts', 'clash', 'surge', 'qx'):
                sys.exit('manifest.json: 导出 %s 的 format 不认识: %s' % (name, e['format']))
            print('%s\t%s\t%s\t%s' % (e['format'], out_name(e['from']),
                                      e['out'], e.get('title', 'FusionBlock')))

    elif cmd == 'builder':
        print(pkgs[sys.argv[2]].get('builder', 'optimize'))

    elif cmd == 'out':
        print(out_name(sys.argv[2]))

    elif cmd == 'check':
        for name, p in pkgs.items():
            if p.get('check'):
                print(name)

    elif cmd == 'note':
        for n in man.get('dead_sources_note', []):
            print('  ' + n)

    else:
        sys.exit('未知子命令: %s' % cmd)


if __name__ == '__main__':
    main()
