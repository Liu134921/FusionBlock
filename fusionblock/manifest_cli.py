# -*- coding: utf-8 -*-
"""兼容层：保留 `python3 tools/manifest.py <cmd>` 的 TSV 查询接口。

新代码请直接用 `fusionblock.manifest.Manifest`；这里只服务旧脚本和外部消费方。
"""
from __future__ import annotations

import sys

from .manifest import Manifest, ManifestError


def _rel(path, root) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _emit(values) -> None:
    for v in values:
        if '\n' in v:
            raise ManifestError('参数不能含换行: %r' % v[:40])
        print(v)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else 'packages'
    try:
        man = Manifest.load()
    except ManifestError as e:
        print('manifest 错误: %s' % e, file=sys.stderr)
        return 2

    if cmd == 'urls':
        for s in man.sources.values():
            print('%s\t%s\t%s\t%s' % (s.name, s.expanded_url, s.file, s.group))

    elif cmd == 'derived':
        # schema v2 起不再有 shell 预处理，纯域名由 optimize 直接消化
        return 0

    elif cmd == 'files':
        need = set()
        for p in man.packages.values():
            for ref in p.sources:
                need.add(man.resolve(ref, p.name).name)
        for f in sorted(need):
            print(f)

    elif cmd == 'unused':
        for name in man.unused_sources():
            print(name)

    elif cmd == 'packages':
        want = argv[1] if len(argv) > 1 else None
        for name, p in man.packages.items():
            if want is None or p.builder == want:
                print(name)

    elif cmd == 'builder':
        print(man.packages[argv[1]].builder)

    elif cmd == 'args':
        pkg = argv[1]
        p = man.packages[pkg]
        vals = ['--in'] + [_rel(man.resolve(r, pkg), man.root) for r in p.sources]
        vals += ['--name', man.out_name(pkg), '--title', p.title, '--desc', p.desc]
        _emit(vals)

    elif cmd == 'out':
        print(man.out_name(argv[1]))

    elif cmd == 'exports':
        # 跨格式导出已下线，只保留 AdGuard 语法产物
        return 0

    elif cmd == 'check':
        for name in man.packages_to_check():
            print(name)

    elif cmd == 'note':
        for note in man.dead_sources_note:
            print('  ' + note)

    else:
        print('未知子命令: %s' % cmd, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
