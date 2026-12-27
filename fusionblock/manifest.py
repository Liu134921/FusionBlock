# -*- coding: utf-8 -*-
"""manifest.json 的强类型加载与校验。

manifest 是唯一的构建口径：上游地址、落盘名、每个包吃哪些源、导出哪些格式。
本模块只负责「读进来 + 校验 + 解析成路径」，不执行任何构建动作。

任何字段缺失、引用不存在、落盘名冲突、字段含换行/tab，都会在加载时报
ManifestError —— 不再等到 shell 拼参数时才炸。
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / 'tools' / 'manifest.json'
LISTS = ROOT / 'lists'
RAW_PREFIX = 'https://raw.githubusercontent.com/'

KNOWN_BUILDERS = {'optimize', 'helium'}
# manifest 里禁止出现的控制字符：它们会被 TSV 兼容层和 shell 消费方截断
_BAD_CHARS = ('\t', '\n', '\r')


class ManifestError(Exception):
    """manifest.json 不合法，或包引用了不存在的源。"""


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    file: str
    group: str = '未分组'
    required: bool = True
    min_bytes: int = 1000
    note: str = ''
    # 上游自己的精简变体（如 OISD Small、HaGeZi Light、AdGuard DNS filter）。
    # 有就填，Helium 包优先吃它，没有就退回全量版再自己裁。
    lite_url: str = ''
    lite_file: str = ''

    @property
    def expanded_url(self) -> str:
        """raw://owner/repo/... -> https://raw.githubusercontent.com/owner/repo/..."""
        if self.url.startswith('raw://'):
            return RAW_PREFIX + self.url[len('raw://'):]
        return self.url

    @property
    def expanded_lite_url(self) -> str:
        if self.lite_url.startswith('raw://'):
            return RAW_PREFIX + self.lite_url[len('raw://'):]
        return self.lite_url

    @property
    def has_lite(self) -> bool:
        return bool(self.lite_url and self.lite_file)


@dataclass(frozen=True)
class Input:
    name: str
    file: str
    note: str = ''


@dataclass(frozen=True)
class Package:
    name: str
    title: str
    desc: str
    sources: tuple[str, ...]
    builder: str = 'optimize'
    check: bool = False


@dataclass(frozen=True)
class Manifest:
    schema_version: int
    sources: dict[str, Source]
    inputs: dict[str, Input]
    packages: dict[str, Package]
    dead_sources_note: tuple[str, ...] = ()
    root: Path = ROOT

    # ---------- 路径解析 ----------

    def out_name(self, pkg: str) -> str:
        return 'FusionBlock-%s.txt' % pkg

    def out_path(self, pkg: str) -> Path:
        return self.root / self.out_name(pkg)

    def resolve(self, ref: str, for_pkg: str = '') -> Path:
        """源名 / 输入名 -> 实际文件路径。Helium 包优先用上游的精简变体。"""
        if ref in self.sources:
            src = self.sources[ref]
            use_lite_variant = for_pkg in self.packages and self.packages[for_pkg].builder == 'helium'
            if use_lite_variant and src.has_lite:
                return self.root / 'lists' / src.lite_file
            return self.root / 'lists' / src.file
        if ref in self.inputs:
            return self.root / self.inputs[ref].file
        where = ('包 %s ' % for_pkg) if for_pkg else ''
        raise ManifestError('%s引用了未知的源 "%s"' % (where, ref))

    def package_inputs(self, pkg: str) -> list[Path]:
        p = self.packages[pkg]
        return [self.resolve(ref, pkg) for ref in p.sources]

    def packages_with_builder(self, builder: str) -> list[str]:
        return [n for n, p in self.packages.items() if p.builder == builder]

    def packages_to_check(self) -> list[str]:
        return [n for n, p in self.packages.items() if p.check]

    def referenced(self) -> set[str]:
        used: set[str] = set()
        for p in self.packages.values():
            used.update(p.sources)
        return used

    def unused_sources(self) -> list[str]:
        used = self.referenced()
        return [n for n, s in self.sources.items() if n not in used and s.required]

    # ---------- 加载 ----------

    @classmethod
    def load(cls, path: Path | str | None = None) -> 'Manifest':
        p = Path(path) if path else MANIFEST_PATH
        try:
            with open(p, encoding='utf-8') as fh:
                raw = json.load(fh)
        except FileNotFoundError:
            raise ManifestError('找不到 manifest: %s' % p)
        except json.JSONDecodeError as e:
            raise ManifestError('manifest JSON 解析失败: %s' % e)
        return cls.from_dict(raw, root=p.parent.parent)

    @classmethod
    def from_dict(cls, raw: dict, root: Path = ROOT) -> 'Manifest':
        if not isinstance(raw, dict):
            raise ManifestError('manifest 顶层必须是对象')

        def need_str(obj: dict, key: str, where: str, default: str = '') -> str:
            v = obj.get(key, default)
            if not isinstance(v, str):
                raise ManifestError('%s.%s 必须是字符串' % (where, key))
            for ch in _BAD_CHARS:
                if ch in v:
                    raise ManifestError('%s.%s 不能含制表符或换行' % (where, key))
            return v

        sources: dict[str, Source] = {}
        for name, s in (raw.get('sources') or {}).items():
            where = 'sources.%s' % name
            if not isinstance(s, dict):
                raise ManifestError('%s 必须是对象' % where)
            url = need_str(s, 'url', where)
            file = need_str(s, 'file', where)
            if not url or not file:
                raise ManifestError('%s 缺 url 或 file' % where)
            if '/' in file or '\\' in file:
                raise ManifestError('%s.file 只能是文件名，不能带目录: %s' % (where, file))
            lite_url = need_str(s, 'lite_url', where)
            lite_file = need_str(s, 'lite_file', where)
            if bool(lite_url) != bool(lite_file):
                raise ManifestError('%s 的 lite_url 与 lite_file 必须同时给' % where)
            if lite_file and ('/' in lite_file or '\\' in lite_file):
                raise ManifestError('%s.lite_file 只能是文件名: %s' % (where, lite_file))
            sources[name] = Source(
                name=name, url=url, file=file,
                group=need_str(s, 'group', where, '未分组') or '未分组',
                required=bool(s.get('required', True)),
                min_bytes=int(s.get('min_bytes', 1000)),
                note=need_str(s, 'note', where),
                lite_url=lite_url, lite_file=lite_file,
            )

        files = {}
        for name, s in sources.items():
            for f in (s.file, s.lite_file):
                if not f:
                    continue
                if f in files:
                    raise ManifestError('sources.%s 与 sources.%s 落盘名相同: %s'
                                        % (files[f], name, f))
                files[f] = name

        inputs: dict[str, Input] = {}
        for name, i in (raw.get('inputs') or {}).items():
            where = 'inputs.%s' % name
            if not isinstance(i, dict):
                raise ManifestError('%s 必须是对象' % where)
            file = need_str(i, 'file', where)
            if not file:
                raise ManifestError('%s 缺 file' % where)
            inputs[name] = Input(name=name, file=file, note=need_str(i, 'note', where))

        packages: dict[str, Package] = {}
        for name, p in (raw.get('packages') or {}).items():
            where = 'packages.%s' % name
            if not isinstance(p, dict):
                raise ManifestError('%s 必须是对象' % where)
            refs = p.get('sources') or []
            if not isinstance(refs, list) or not refs:
                raise ManifestError('%s.sources 必须是非空数组' % where)
            for ref in refs:
                if ref not in sources and ref not in inputs:
                    raise ManifestError('%s 引用了未知的源 "%s"' % (where, ref))
            builder = need_str(p, 'builder', where, 'optimize') or 'optimize'
            if builder not in KNOWN_BUILDERS:
                raise ManifestError('%s.builder 不认识: %s' % (where, builder))
            packages[name] = Package(
                name=name,
                title=need_str(p, 'title', where) or ('FusionBlock %s' % name),
                desc=need_str(p, 'desc', where),
                sources=tuple(refs),
                builder=builder,
                check=bool(p.get('check', False)),
            )

        dead = raw.get('dead_sources_note') or []
        if not isinstance(dead, list) or not all(isinstance(x, str) for x in dead):
            raise ManifestError('dead_sources_note 必须是字符串数组')

        if not packages:
            raise ManifestError('packages 不能为空')

        return cls(
            schema_version=int(raw.get('schema_version', 1)),
            sources=sources,
            inputs=inputs,
            packages=packages,
            dead_sources_note=tuple(dead),
            root=Path(root),
        )

    def describe(self) -> str:
        return ('%d 个源 / %d 个本地输入 / %d 个产物包'
                % (len(self.sources), len(self.inputs), len(self.packages)))
