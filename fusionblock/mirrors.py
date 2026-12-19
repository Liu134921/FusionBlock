# -*- coding: utf-8 -*-
"""镜像探活：每次构建把公共反代挨个测一遍，结果写进 mirrors.json。

订阅地址全靠复制粘贴，能不能连上决定用户留不留。公共反代随时可能限速、
失效或者被墙，所以不能把某一个写死在代码里——每轮构建实测，站点取当前
能用的那个。

排序口径：能连上 → 拿到的是本次构建 → 产物大小对得上 → 延迟低。
延迟是 GitHub 机房量出来的，不代表国内网络，只在都可用时排个先后。
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

CST = timezone(timedelta(hours=8))

REPO = 'Liu134921/FusionBlock'
BRANCH = 'main'

# {f} 替换成文件名。列表顺序即同档默认优先级。
MIRRORS: list[tuple[str, str]] = [
    ('ghfast.top', 'https://ghfast.top/https://raw.githubusercontent.com/{repo}/{branch}/{f}'),
    ('gh-proxy.org', 'https://gh-proxy.org/https://raw.githubusercontent.com/{repo}/{branch}/{f}'),
    ('gh-proxy.com', 'https://gh-proxy.com/https://raw.githubusercontent.com/{repo}/{branch}/{f}'),
    ('ghproxy.net', 'https://ghproxy.net/https://raw.githubusercontent.com/{repo}/{branch}/{f}'),
    ('gitmirror', 'https://raw.gitmirror.com/{repo}/{branch}/{f}'),
    ('jsdelivr', 'https://cdn.jsdelivr.net/gh/{repo}@{branch}/{f}'),
    ('statically', 'https://cdn.statically.io/gh/{repo}/{branch}/{f}'),
    ('raw', 'https://raw.githubusercontent.com/{repo}/{branch}/{f}'),
]

PROBE = 'latest.json'
SIZE_PROBE = 'FusionBlock-Ads-Lite.txt'


def _url(base: str, name: str) -> str:
    return base.format(repo=REPO, branch=BRANCH, f=name)


def _get(url: str, timeout: float, method: str = 'GET') -> tuple[bytes, int | None]:
    req = urllib.request.Request(url, method=method, headers={'User-Agent': 'FusionBlock-probe'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read() if method == 'GET' else b''
        n = r.headers.get('Content-Length')
        return body, int(n) if n and n.isdigit() else None


def _remote_size(url: str, timeout: float) -> int | None:
    """HEAD 很多反代不给 Content-Length，退回只取一个字节问 Content-Range。"""
    try:
        _, n = _get(url, timeout, method='HEAD')
        if n is not None:
            return n
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        pass
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'FusionBlock-probe', 'Range': 'bytes=0-0'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            cr = r.headers.get('Content-Range') or ''
            if '/' in cr:
                total = cr.rsplit('/', 1)[1]
                return int(total) if total.isdigit() else None
            n = r.headers.get('Content-Length')
            return int(n) if n and n.isdigit() else None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return None


def _timed(url: str, timeout: float, tries: int = 3) -> tuple[int | None, bytes, str]:
    """取最快的一次。全失败就把最后一次的错因带回去。"""
    best: int | None = None
    body = b''
    err = ''
    for _ in range(tries):
        t0 = time.monotonic()
        try:
            body, _ = _get(url, timeout)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            err = type(e).__name__
            continue
        dt = int((time.monotonic() - t0) * 1000)
        best = dt if best is None else min(best, dt)
        break
    return best, body, err


def _probe_one(base: str, version: str, size: int, timeout: float) -> dict:
    url = _url(base, PROBE)
    ms, body, err = _timed(url, timeout)
    ok = ms is not None and b'"version"' in body
    fresh = False
    if ok:
        try:
            fresh = json.loads(body.decode('utf-8')).get('version') == version
        except (ValueError, UnicodeDecodeError):
            fresh = False

    size_ok: bool | None = None
    if ok:
        n = _remote_size(_url(base, SIZE_PROBE), timeout)
        size_ok = None if n is None else n == size

    return {'base': base, 'ok': ok, 'ms': ms, 'fresh': fresh, 'size_ok': size_ok, 'err': err}


def _rank(m: dict) -> tuple:
    direct = m['name'] == 'raw'
    return (direct, not m['ok'], not m['fresh'], m['size_ok'] is not True,
            m['ms'] if m['ms'] is not None else 1 << 30)


def run_mirrors(root: Path, timeout: float = 8.0, jobs: int = 8) -> dict:
    root = Path(root)
    latest = json.loads((root / 'latest.json').read_text('utf-8')) if (root / 'latest.json').is_file() else {}
    version = latest.get('version', '')
    prod = root / SIZE_PROBE
    size = prod.stat().st_size if prod.is_file() else 0

    with ThreadPoolExecutor(max_workers=jobs) as ex:
        rows = list(ex.map(lambda b: _probe_one(b, version, size, timeout), [b for _, b in MIRRORS]))

    names = {b: n for n, b in MIRRORS}
    for m in rows:
        m['name'] = names[m['base']]
    out = sorted(rows, key=_rank)

    data = {
        'checked_at': datetime.now(CST).isoformat(timespec='minutes'),
        'version': version,
        'mirrors': out,
    }
    Path(root / 'mirrors.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', 'utf-8')
    best = next((m['name'] for m in out if m['ok'] and m['fresh'] and m['name'] != 'raw'), None)
    print(f'镜像 {sum(m["ok"] for m in out)}/{len(out)} 可用，首选 {best or "无"}')
    return data
