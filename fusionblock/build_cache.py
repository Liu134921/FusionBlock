# -*- coding: utf-8 -*-
"""无变更构建的快速跳过。

每次完整构建成功后把「脚本/清单静态指纹 + 各上游文件摘要」写进
`.build-cache.json`（跟踪在仓库里）。下次 `all --no-fetch` 如果
`.input-digests.json`（fetch 阶段写入）与它完全对得上、产物也齐，
就直接退出，不进解析/化简/体检。

注意：这里只证明「输入和上次构建完全一致」，不代表有变更时也能 0s。
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

STATE_NAME = '.build-cache.json'
DIGEST_NAME = '.input-digests.json'
SCHEMA = 1


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def _manifest(root: Path) -> dict | None:
    data = _read_json(root / 'tools' / 'manifest.json')
    return data if isinstance(data, dict) else None


def expected_inputs(man: dict) -> list[str]:
    files = set()
    for src in (man.get('sources') or {}).values():
        if isinstance(src, dict) and src.get('file'):
            files.add(src['file'])
            if src.get('lite_url') and src.get('lite_file'):
                files.add(src['lite_file'])
    return sorted(files)


def static_digest(root: Path, man: dict) -> str:
    """构建代码 + manifest + 手写输入的内容指纹；任一改动都要重算。"""
    paths = [root / 'tools' / 'manifest.json']
    paths += sorted((root / 'fusionblock').glob('*.py'))
    core_src = root / 'core' / 'src'
    if core_src.is_dir():
        paths += sorted(core_src.glob('*.rs'))
    for name in ('Cargo.toml', 'Cargo.lock'):
        p = root / 'core' / name
        if p.is_file():
            paths.append(p)
    for item in (man.get('inputs') or {}).values():
        if isinstance(item, dict) and item.get('file'):
            paths.append(root / item['file'])

    h = hashlib.sha256()
    seen: set[str] = set()
    for p in paths:
        try:
            rel = p.relative_to(root).as_posix()
        except ValueError:
            rel = str(p)
        if rel in seen:
            continue
        seen.add(rel)
        h.update(rel.encode('utf-8'))
        h.update(b'\0')
        h.update(_sha256(p).encode('ascii'))
        h.update(b'\n')
    return h.hexdigest()


def _outputs_ready(root: Path, man: dict) -> bool:
    names = list((man.get('packages') or {}).keys())
    if not names:
        return False
    if not (root / 'latest.json').is_file():
        return False
    for name in names:
        if not (root / ('FusionBlock-%s.txt' % name)).is_file():
            return False
        if not (root / 'reports' / ('FusionBlock-%s-REPORT.txt' % name)).is_file():
            return False
        if (man['packages'][name] or {}).get('check'):
            if not (root / 'reports' / ('FusionBlock-%s-CHECK.txt' % name)).is_file():
                return False
    return True


def try_fast_skip(root: Path) -> bool:
    """没有变化且产物齐全时返回 True；任何不确定都返回 False 走完整构建。"""
    try:
        man = _manifest(root)
        if not man:
            return False
        state = _read_json(root / STATE_NAME)
        if not isinstance(state, dict) or state.get('schema') != SCHEMA:
            return False
        if state.get('static') != static_digest(root, man):
            return False

        inputs = state.get('inputs')
        digests = _read_json(root / 'lists' / DIGEST_NAME)
        if not isinstance(inputs, dict) or not isinstance(digests, dict):
            return False
        files = expected_inputs(man)
        if sorted(inputs) != files or sorted(digests) != files:
            return False
        for name in files:
            info = digests.get(name)
            if not isinstance(info, dict):
                return False
            if info.get('sha256') != inputs.get(name):
                return False
            p = root / 'lists' / name
            st = p.stat()
            if st.st_size != info.get('size') or st.st_mtime_ns != info.get('mtime_ns'):
                return False
        return _outputs_ready(root, man)
    except (OSError, ValueError, TypeError):
        return False


def save_state(root: Path, man: dict, version: str = '') -> None:
    """完整构建成功后调用。缺摘要时顺手补算一遍（首次本地构建）。"""
    lists = root / 'lists'
    old_digests = _read_json(lists / DIGEST_NAME)
    if not isinstance(old_digests, dict):
        old_digests = {}
    files = expected_inputs(man)
    digests: dict[str, dict] = {}
    for name in files:
        path = lists / name
        if not path.is_file():
            continue
        st = path.stat()
        old = old_digests.get(name) or {}
        sha = old.get('sha256')
        if (not sha or old.get('size') != st.st_size
                or old.get('mtime_ns') != st.st_mtime_ns):
            sha = _sha256(path)
        digests[name] = {'sha256': sha, 'size': st.st_size,
                         'mtime_ns': st.st_mtime_ns}

    tmp = lists / (DIGEST_NAME + '.part')
    tmp.write_text(json.dumps(digests, ensure_ascii=False, indent=1, sort_keys=True),
                   encoding='utf-8')
    os.replace(tmp, lists / DIGEST_NAME)

    state = {
        'schema': SCHEMA,
        'version': version,
        'static': static_digest(root, man),
        'inputs': {name: info['sha256'] for name, info in sorted(digests.items())},
    }
    tmp = root / (STATE_NAME + '.part')
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1, sort_keys=True) + '\n',
                   encoding='utf-8')
    os.replace(tmp, root / STATE_NAME)