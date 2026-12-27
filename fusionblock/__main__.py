# -*- coding: utf-8 -*-
import os
import sys
from pathlib import Path


def _can_fast_skip(argv: list[str]) -> bool:
    """只认 CI 的无变更路径：all --no-fetch（可带并发/超时参数）。"""
    if not argv or argv[0] != 'all' or '--no-fetch' not in argv:
        return False
    if os.environ.get('FB_STAMP'):
        return False
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == '--no-fetch':
            i += 1
        elif a in ('--jobs', '--timeout', '--retries'):
            i += 2
        else:
            return False
    return True


def _main() -> int:
    if _can_fast_skip(sys.argv[1:]):
        from .build_cache import try_fast_skip
        root = Path(__file__).resolve().parent.parent
        if try_fast_skip(root):
            print('=== 无变更，跳过构建')
            return 0
    from .cli import main
    return main()


if __name__ == '__main__':
    sys.exit(_main())
