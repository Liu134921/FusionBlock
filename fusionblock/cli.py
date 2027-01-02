# -*- coding: utf-8 -*-
"""命令行入口：fetch / build / check / latest / all / manifest。

一条命令跑完整条流水线：

    python3 -m fusionblock all

CI 与本地走同一条路径，全部是 Python，没有 shell 包装。
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import check as check_mod
from . import latest as latest_mod
from .cosmetic import merge_cosmetic
from .dedupe import filter_ads, mixed_files, security_domains
from .helium import build_helium
from .fetch import run_fetch
from .manifest import Manifest, ManifestError
from .optimize import optimize
from .redirect import convert_rules
from .output import atomic_write, render_product
from .report import render_optimize
from .rules import Parsed, parse_files

CST = timezone(timedelta(hours=8))

# Rust 核心（core/）。编出来就用它，没编就用同语义的 Python 实现
CORE = Path(__file__).resolve().parent.parent / 'core' / 'target' / 'release' / 'fbcore'


def core_binary() -> str:
    p = os.environ.get('FB_CORE') or str(CORE)
    return p if Path(p).is_file() else ''


def run_core(man: Manifest, names: list[str], stamp: str) -> tuple[dict, dict] | None:
    """调 Rust 核心出产物，返回 (统计, 体检计数)。失败返回 None，交给 Python 兜底。"""
    bin_path = core_binary()
    if not bin_path:
        return None
    cmd = [bin_path, 'build', '--root', str(man.root),
           '--manifest', str(man.root / 'tools' / 'manifest.json'),
           '--stamp', stamp, '--packages', ','.join(names)]
    cp = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)
    if cp.returncode != 0:
        print('[core] 退出码 %d，改走 Python 实现' % cp.returncode, file=sys.stderr)
        return None
    try:
        data = json.loads(cp.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        print('[core] 输出不是 JSON，改走 Python 实现', file=sys.stderr)
        return None
    outcomes = {d['name']: {'net': d['net'], 'exc': d['exc'],
                            'cosmetic': d['cosmetic'], 'raw': d['raw'],
                            'mb': d['mb'], 'rules': d.get('rules', 0)} for d in data}
    counts = {d['name']: {'severe': d.get('severe', 0),
                          'watch': d.get('watch', 0),
                          'known_func': d.get('known_func', 0)}
              for d in data if 'severe' in d}
    return outcomes, counts


def current_stamp() -> str:
    return os.environ.get('FB_STAMP') or datetime.now(CST).strftime('%Y.%m.%d.%H%M')


def _print_report(pkg: str, parsed: Parsed, result) -> None:
    print('=== %s' % pkg)
    print(render_optimize(parsed, result))


def build_packages(man: Manifest, names: list[str], stamp: str,
                   dry: bool = False, limit: int | None = None,
                   views: dict[str, Parsed] | None = None
                   ) -> tuple[dict[str, dict], list[str]]:
    """构建产物，返回 ({包名: 统计}, 错误列表)。

    views 给了就把「写进产物的那份内容」放进去，体检直接拿来用，
    省掉再读一遍文件、再解析一遍的开销。
    """
    outcomes: dict[str, dict] = {}
    errors: list[str] = []
    security_cache: dict[str, set[str]] = {}

    def apply_dedupe(pkg_name: str, parsed: Parsed, result):
        fam = family(pkg_name)
        if fam != 'Ads':
            return result
        edition = 'Helium' if pkg_name.endswith('-Helium') else 'Neon'
        if edition not in security_cache:
            security_cache[edition] = security_domains(man, edition)
        sec = security_cache[edition]
        if not sec:
            return result
        kept, removed = filter_ads(parsed, result.kept, sec, mixed_files(man, pkg_name))
        if removed:
            print('    跨列表去重：删除 %d 条 Ads 中仅混合源带来的安全类重复域名' % removed)
            result.kept = kept
        return result

    # 同名 Helium 紧跟在 Neon 后面构建：解析结果能直接复用，不用把同一批上游再读一遍
    def family(n: str) -> str:
        for suffix in ('-Neon', '-Helium'):
            if n.endswith(suffix):
                return n[:-len(suffix)]
        return n

    def order(n: str) -> tuple[str, bool]:
        return (family(n), n.endswith('-Helium'))

    names = sorted(names, key=order)
    cache_key: tuple | None = None
    cache: Parsed | None = None

    for name in names:
        pkg = man.packages[name]
        paths = man.package_inputs(name)
        missing = [str(p.relative_to(man.root)) for p in paths if not p.is_file()]
        if missing:
            errors.append('[%s] 缺输入 %s —— 先跑 python3 -m fusionblock fetch'
                          % (name, ', '.join(missing)))
            continue

        key = (tuple(str(p) for p in paths), limit)
        if key != cache_key:
            cache = parse_files(paths, limit=limit)
            cache_key = key
        parsed = cache
        if pkg.builder == 'helium':
            base = family(name)
            ad_sources = None
            if base == 'Ads':
                # 按这个 Helium 包自己的输入算共识；Helium 吃的是上游精简变体，
                # 拿 Ads 全量源的文件名去对会一个都对不上
                hand = {i.file for i in man.inputs.values()}
                ad_sources = frozenset(p.name for p in paths) - hand
            parsed, lstats = build_helium(parsed, ad_sources,
                                        generic_cosmetic=(base == 'Annoyance'))
            print('=== %s' % name)
            print('== Helium 抽取')
            print('   核心域名 %d（专用源 %d / 跨源共识 %d / 广告词命中 %d / 祖先覆盖 -%d）'
                  % (lstats['域名'], lstats['专用源域名'], lstats['跨源共识'],
                     lstats['广告词域'], lstats['祖先覆盖']))
            print('   候选规则 %d（含例外 %d）' % (len(parsed.net), lstats['例外']))
            result = apply_dedupe(name, parsed, optimize(parsed))
            _print_report(name, parsed, result)
        else:
            result = apply_dedupe(name, parsed, optimize(parsed))
            _print_report(name, parsed, result)
        if dry:
            continue

        merged, cstats = merge_cosmetic(parsed.cosmetic)
        if cstats['saved']:
            print('    元素隐藏归并：%d 组，%d -> %d 条（省 %d）'
                  % (cstats['merged_groups'], cstats['in'], cstats['out'], cstats['saved']))
        # 解析结果可能被相邻的 Helium 复用，别就地改，另拼一份给输出用
        out = Parsed(net=parsed.net, exc=parsed.exc, cosmetic=merged,
                     domain_sources=parsed.domain_sources, raw=parsed.raw,
                     stats=parsed.stats)
        if not cstats['saved']:
            out.cosmetic = parsed.cosmetic

        kept_rules = convert_rules(result.kept)
        product = render_product(pkg, out, kept_rules, stamp)
        out_path = man.root / man.out_name(name)
        atomic_write(out_path, product)

        report_dir = man.root / 'reports'
        actual_rules = latest_mod.count_rules(out_path)
        report_text = render_optimize(parsed, result)
        report_text += ('\n\n== 产物\n   实际有效条目 %d（压缩后，与 latest.json 一致）'
                        % actual_rules)
        atomic_write(report_dir / ('%s-REPORT.txt' % out_path.stem), report_text + '\n')

        if views is not None:
            views[name] = Parsed(net=list(kept_rules), exc=out.exc,
                                 cosmetic=out.cosmetic, raw=out.raw)
        outcomes[name] = {
            'rules': actual_rules,
            'net': len(kept_rules),
            'exc': len(parsed.exc),
            'cosmetic': len(parsed.cosmetic),
            'raw': len(parsed.raw),
            'mb': out_path.stat().st_size / 1048576,
        }
        print('=== %s 完成：网络规则 %d / 例外 %d / 元素隐藏 %d / 原样保留 %d，%.2f MB'
              % (name, len(kept_rules), len(parsed.exc), len(parsed.cosmetic),
                 len(parsed.raw), outcomes[name]['mb']))
    return outcomes, errors


def run_checks(man: Manifest, names: list[str] | None = None,
               views: dict[str, Parsed] | None = None
               ) -> dict[str, dict[str, int]]:
    names = names or man.packages_to_check()
    views = views or {}
    counts: dict[str, dict[str, int]] = {}
    for name in names:
        product = man.root / man.out_name(name)
        if not product.is_file():
            print('[check] %s 不在，跳过（只构建了子集？）' % product.name)
            continue
        report = man.root / 'reports' / ('%s-CHECK.txt' % product.stem)
        view = views.get(name)
        if view is not None:
            res = check_mod.inspect(view)
            atomic_write(report, check_mod.render(product.name, res) + '\n')
        else:
            res, _ = check_mod.check_file(product, report)
        counts[name] = res.counts()
        print('=== 体检 %s：严重 %d / 关注 %d / 已知功能域 %d / 轻微 %d'
              % (name, len(res.severe), len(res.watch),
                 len(res.known_func), len(res.minor)))
    return counts


def _select(man: Manifest, names: list[str]) -> list[str]:
    if not names:
        return list(man.packages)
    unknown = [n for n in names if n not in man.packages]
    if unknown:
        raise ManifestError('未知产物包: %s' % ', '.join(unknown))
    return names


# ---------- 子命令 ----------

def cmd_fetch(args) -> int:
    man = Manifest.load()
    return 0 if run_fetch(man, jobs=args.jobs, timeout=args.timeout,
                          retries=args.retries) else 1


def cmd_build(args) -> int:
    man = Manifest.load()
    names = _select(man, args.packages)
    stamp = args.stamp or current_stamp()
    print('构建版本 %s%s' % (stamp, '（dry run）' if args.dry else ''))
    _, errors = build_packages(man, names, stamp, dry=args.dry, limit=args.limit)
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        return 2
    return 0


def cmd_check(args) -> int:
    man = Manifest.load()
    names = args.packages or None
    if names:
        unknown = [n for n in names if n not in man.packages]
        if unknown:
            raise ManifestError('未知产物包: %s' % ', '.join(unknown))
    counts = run_checks(man, names)
    return 3 if any(c.get('severe') for c in counts.values()) else 0


def cmd_latest(args) -> int:
    man = Manifest.load()
    try:
        data = latest_mod.write(man)
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 1
    print(json.dumps(data, ensure_ascii=False, indent=1))
    return 0


def cmd_all(args) -> int:
    man = Manifest.load()
    stamp = args.stamp or current_stamp()
    print('构建版本 %s（%s）' % (stamp, man.describe()))
    use_core = (not args.python) and not args.dry and not args.limit and bool(core_binary())
    if use_core:
        print('核心：%s' % ('Rust' if core_binary().endswith('fbcore') else core_binary()))

    if not args.no_fetch:
        if not run_fetch(man, jobs=args.jobs, timeout=args.timeout,
                         retries=args.retries):
            print('上游拉取不完整，中止', file=sys.stderr)
            return 1
    else:
        from .fetch import missing_inputs
        missing = missing_inputs(man)
        if missing:
            print('缺输入：%s' % ', '.join(missing), file=sys.stderr)
            return 1

    names = _select(man, args.packages)
    core = run_core(man, names, stamp) if use_core else None
    if core is not None:
        outcomes, counts = core
    else:
        views: dict[str, Parsed] = {}
        outcomes, errors = build_packages(man, names, stamp, dry=args.dry,
                                          limit=args.limit, views=views)
        if errors:
            for e in errors:
                print(e, file=sys.stderr)
            return 2
        if args.dry:
            return 0
        counts = run_checks(man, views=views)

    # 体检闸门：严重误杀大于 0 就不落 latest.json、不返回成功，CI 也就不会提交
    bad = {n: c['severe'] for n, c in counts.items() if c.get('severe')}
    if bad:
        for n, k in bad.items():
            print('[gate] %s 严重 %d 条，阻断发布（产物已生成，报告见 reports/）'
                  % (n, k), file=sys.stderr)
        return 3

    rule_counts = {n: o['rules'] for n, o in outcomes.items()
                   if isinstance(o.get('rules'), int) and o.get('rules') > 0}
    try:
        latest_mod.write(man, counts, rule_counts or None)
    except RuntimeError as e:
        print('[latest] %s' % e, file=sys.stderr)
        return 1 if set(names) == set(man.packages) else 0
    if set(names) == set(man.packages) and not args.dry and not args.limit:
        from .build_cache import save_state
        save_state(man.root,
                   json.loads((man.root / 'tools' / 'manifest.json').read_text(encoding='utf-8')),
                   stamp)
    print('=== latest.json 已更新')
    return 0


def cmd_manifest(args) -> int:
    from . import manifest_cli
    return manifest_cli.main(args.rest)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog='python3 -m fusionblock',
                                 description='FusionBlock 构建管线（纯 Python）')
    sub = ap.add_subparsers(dest='command')

    p = sub.add_parser('fetch', help='拉取上游到 lists/')
    p.add_argument('--jobs', type=int, default=6, help='并发数（默认 6）')
    p.add_argument('--timeout', type=int, default=120, help='单请求超时秒数')
    p.add_argument('--retries', type=int, default=3, help='重试次数')
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser('build', help='出产物 + 报告（不跑体检）')
    p.add_argument('packages', nargs='*', help='只构建指定包，默认全部')
    p.add_argument('--dry', action='store_true', help='只打优化报告，不落盘')
    p.add_argument('--limit', type=int, default=0, help='每个输入只读前 N 行')
    p.add_argument('--stamp', default='', help='固定版本号，默认当前时间')
    p.set_defaults(func=cmd_build)

    p = sub.add_parser('check', help='关键服务体检')
    p.add_argument('packages', nargs='*', help='只体检指定包，默认 manifest 标记的包')
    p.set_defaults(func=cmd_check)

    p = sub.add_parser('latest', help='生成 latest.json')
    p.set_defaults(func=cmd_latest)

    p = sub.add_parser('all', help='fetch + build + check + latest')
    p.add_argument('packages', nargs='*', help='只处理指定包，默认全部')
    p.add_argument('--jobs', type=int, default=6)
    p.add_argument('--timeout', type=int, default=120)
    p.add_argument('--retries', type=int, default=3)
    p.add_argument('--dry', action='store_true')
    p.add_argument('--limit', type=int, default=0)
    p.add_argument('--stamp', default='')
    p.add_argument('--no-fetch', action='store_true', help='复用 lists/ 里已有文件')
    p.add_argument('--python', action='store_true', help='强制走 Python 实现，不用 Rust 核心')
    p.set_defaults(func=cmd_all)

    p = sub.add_parser('manifest', help='兼容旧版 tools/manifest.py 的查询子命令')
    p.add_argument('rest', nargs=argparse.REMAINDER)
    p.set_defaults(func=cmd_manifest)

    args = ap.parse_args(argv)
    if not getattr(args, 'command', None):
        ap.print_help()
        return 1
    if getattr(args, 'limit', 0) == 0:
        args.limit = None

    try:
        return args.func(args)
    except ManifestError as e:
        print('manifest 错误: %s' % e, file=sys.stderr)
        return 2
    except OSError as e:
        print('IO 错误: %s' % e, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('中断', file=sys.stderr)
        return 130
