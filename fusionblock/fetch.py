# -*- coding: utf-8 -*-
"""上游拉取：并发下载 + 内容校验 + 条件请求缓存。

不再依赖 curl。每条源独立重试、独立校验，任何一条拉不到都会在结束时明确列出，
由调用方决定是否中止构建。校验三条件：

  1. HTTP 200（或 304 命中本地缓存）
  2. 体积 >= 源声明的 min_bytes（默认 1000）
  3. 不是 HTML 错误页，且前 300 行里至少 3 行像规则

`GH_FALLBACK=1` 时 raw.githubusercontent.com 自动改走 v4.gh-proxy.org 镜像。
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from .manifest import Manifest, RAW_PREFIX, Source
from .rules import BARE_DOMAIN_RE

USER_AGENT = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
              '(KHTML, like Gecko) Chrome/120 Safari/537.36')
GH_MIRROR = 'https://v4.gh-proxy.org/'
CACHE_NAME = '.fetch-cache.json'
DIGEST_NAME = '.input-digests.json'

# 规则样行：命中任一前缀即可；纯域名单独判
_RULE_HEADS = ('||', '@@', '##', '#@#', '#$#', '#?#', '#%#',
               '0.0.0.0', '127.0.0.1', '::1', 'address=/', '|http')
_RULE_STARTS = ('&', '-', '/', '.', '*')


def _is_ruleish(line: str) -> bool:
    if not line or line[0] in '![':
        return False
    if line.startswith('#'):
        # 单 # 是注释；## / #@# 等是元素隐藏规则
        return line.startswith(('##', '#@#', '#$#', '#?#', '#%#'))
    if any(line.startswith(h) for h in _RULE_HEADS):
        return True
    if line.startswith(_RULE_STARTS) or '$' in line:
        return True
    return bool(BARE_DOMAIN_RE.match(line))


def _looks_like_rules(data: bytes) -> tuple[bool, str]:
    if len(data) < 32:
        return False, '内容过短'
    text = data[:262144].decode('utf-8', errors='ignore').lstrip('\ufeff \r\n\t').lower()
    if text.startswith('<!doctype') or text.startswith('<html') or text.startswith('<head'):
        return False, '返回的是 HTML 页面'

    ruleish = 0
    for line in data[:262144].decode('utf-8', errors='ignore').splitlines()[:3000]:
        if _is_ruleish(line.strip()):
            ruleish += 1
            if ruleish >= 3:
                return True, ''
    return False, '前 3000 行只有 %d 行像规则' % ruleish


@dataclass
class FetchResult:
    name: str
    file: str
    group: str
    status: str          # ok / cached / fail
    size: int = 0
    http: int = 0
    detail: str = ''


def mirror(url: str) -> str:
    if url.startswith(RAW_PREFIX) and os.environ.get('GH_FALLBACK', '0') in ('1', 'true', 'yes'):
        return GH_MIRROR + url
    return url


def _validate(data: bytes, src: Source) -> tuple[bool, str]:
    if len(data) < src.min_bytes:
        return False, '体积 %dB < 门槛 %dB' % (len(data), src.min_bytes)
    ok, why = _looks_like_rules(data)
    return ok, why


def _load_cache(lists: Path) -> dict:
    try:
        return json.loads((lists / CACHE_NAME).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def _save_cache(lists: Path, cache: dict) -> None:
    tmp = lists / (CACHE_NAME + '.part')
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, lists / CACHE_NAME)


def _download(url: str, etag: str | None, last_modified: str | None,
              timeout: int) -> tuple[int, dict, bytes]:
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    if etag:
        req.add_header('If-None-Match', etag)
    if last_modified:
        req.add_header('If-Modified-Since', last_modified)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return getattr(resp, 'status', 200), dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        if e.code == 304:
            return 304, dict(e.headers), b''
        body = b''
        try:
            body = e.read()
        except Exception:
            pass
        return e.code, dict(e.headers or {}), body


def candidate_urls(src: Source) -> list[str]:
    """直连优先；GitHub raw 失败时自动再走一次 v4 镜像兜底。"""
    raw_url = src.expanded_url
    forced = os.environ.get('GH_FALLBACK', '0') in ('1', 'true', 'yes')
    if forced:
        return [mirror(raw_url)]
    urls = [raw_url]
    if raw_url.startswith(RAW_PREFIX):
        urls.append(GH_MIRROR + raw_url)
    return urls


def fetch_one(src: Source, lists: Path, cache: dict,
              timeout: int, retries: int) -> FetchResult:
    dst = lists / src.file
    cached = cache.get(src.file) or {}
    last_detail = ''

    for url in candidate_urls(src):
        same_url = cached.get('url') == url
        etag = cached.get('etag') if same_url else None
        last_modified = cached.get('last_modified') if same_url else None

        for attempt in range(1, retries + 1):
            try:
                status, headers, data = _download(url, etag, last_modified, timeout)
            except Exception as e:  # 网络错误 / 超时 / TLS
                last_detail = '%s: %s' % (type(e).__name__, e)
                time.sleep(min(3 * attempt, 10))
                continue

            if status == 304:
                if dst.is_file():
                    local = dst.read_bytes()
                    ok, why = _validate(local, src)
                    if ok:
                        entry = dict(cached)
                        entry.update(url=url, size=len(local),
                                     sha256=hashlib.sha256(local).hexdigest())
                        cache[src.file] = entry
                        return FetchResult(src.name, src.file, src.group, 'cached',
                                           len(local), 304, '304 未变化')
                    last_detail = '304 但本地副本不合法：%s' % why
                    etag = last_modified = None   # 下一轮无条件重拉
                    continue
                last_detail = '304 但本地没有副本'
                etag = last_modified = None
                continue

            if status != 200:
                last_detail = 'HTTP %s' % status
                # 4xx 不重试，5xx / 429 重试
                if status < 500 and status != 429:
                    break
                time.sleep(min(3 * attempt, 10))
                continue

            ok, why = _validate(data, src)
            if not ok:
                last_detail = why
                # 内容不合法通常不是瞬时问题，但可能命中缓存错误页，重试一次
                time.sleep(1)
                continue

            tmp = lists / ('.%s.part' % src.file)
            with open(tmp, 'wb') as fh:
                fh.write(data)
            os.replace(tmp, dst)
            cache[src.file] = {'url': url, 'etag': headers.get('ETag'),
                               'last_modified': headers.get('Last-Modified'),
                               'size': len(data),
                               'sha256': hashlib.sha256(data).hexdigest()}
            return FetchResult(src.name, src.file, src.group, 'ok', len(data), status,
                               '%dB' % len(data))

    return FetchResult(src.name, src.file, src.group, 'fail', 0, 0, last_detail or '未知错误')


def fetch_all(man: Manifest, jobs: int = 6, timeout: int = 120,
              retries: int = 3) -> list[FetchResult]:
    lists = man.root / 'lists'
    lists.mkdir(parents=True, exist_ok=True)
    cache = _load_cache(lists)

    # 每个源除了全量版，还要单独拉它的精简变体（如果有）
    targets: list[Source] = []
    for src in man.sources.values():
        targets.append(src)
        if src.has_lite:
            targets.append(Source(name=src.name + ' (lite)', url=src.lite_url, file=src.lite_file,
                                  group=src.group, min_bytes=src.min_bytes,
                                  note=src.note))

    results: list[FetchResult] = []
    if jobs <= 1:
        for src in targets:
            results.append(fetch_one(src, lists, cache, timeout, retries))
    else:
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            futures = [(pool.submit(fetch_one, src, lists, cache, timeout, retries), src)
                       for src in targets]
            results = [fut.result() for fut, _ in futures]

    _save_cache(lists, cache)
    _write_digests(man, cache)
    return results


def _write_digests(man: Manifest, cache: dict) -> None:
    """把本次拉取的文件摘要落盘，构建阶段据此判断能否直接跳过。"""
    lists = man.root / 'lists'
    files = set()
    for src in man.sources.values():
        files.add(src.file)
        if src.has_lite:
            files.add(src.lite_file)
    digests: dict[str, dict] = {}
    for name in sorted(files):
        path = lists / name
        if not path.is_file():
            continue
        entry = cache.get(name) or {}
        sha = entry.get('sha256') or hashlib.sha256(path.read_bytes()).hexdigest()
        st = path.stat()
        digests[name] = {'sha256': sha, 'size': st.st_size,
                         'mtime_ns': st.st_mtime_ns}
    tmp = lists / (DIGEST_NAME + '.part')
    tmp.write_text(json.dumps(digests, ensure_ascii=False, indent=1, sort_keys=True),
                   encoding='utf-8')
    os.replace(tmp, lists / DIGEST_NAME)


def missing_inputs(man: Manifest) -> list[str]:
    missing: list[str] = []
    for name, pkg in man.packages.items():
        for ref in pkg.sources:
            path = man.resolve(ref, name)
            if not path.is_file() or path.stat().st_size == 0:
                missing.append(str(path.relative_to(man.root)))
    return sorted(set(missing))


def run_fetch(man: Manifest, jobs: int = 6, timeout: int = 120,
              retries: int = 3, quiet: bool = False) -> bool:
    results = fetch_all(man, jobs=jobs, timeout=timeout, retries=retries)

    if not quiet:
        group = None
        for r in results:
            if r.group != group:
                group = r.group
                print('--- %s' % group)
            if r.status == 'fail':
                print('  FAIL %-28s %s' % (r.file, r.detail))
            else:
                print('  %-6s %-28s %8dB  (HTTP %s)'
                      % (r.status.upper(), r.file, r.size, r.http))

    failed = [r for r in results if r.status == 'fail']
    unused = man.unused_sources()
    if unused and not quiet:
        print('--- 警告：以下源没进任何产物包')
        for name in unused:
            print('  %s' % name)

    missing = missing_inputs(man)
    if missing:
        print('--- 缺失 %d 个输入，构建会中止：' % len(missing))
        for m in missing:
            print('  %s' % m)
    if failed:
        print('--- %d 个源拉取失败' % len(failed))

    if not quiet:
        print('--- 实测失效的源（勿再加回）')
        for note in man.dead_sources_note:
            print('  ' + note)

    return not failed and not missing
