# -*- coding: utf-8 -*-
"""跨列表去重：把 Ads 里只被混合源带进来的安全类域名清掉。

五份列表一起用时，Phishing / Malware 已经整域拦掉的域名，如果 Ads 里也有一条
纯域名规则，就是重复条目。只有「Ads 侧仅由混合源（OISD big / HaGeZi Pro Light /
StevenBlack）带进来」的才删；Ads 自己的广告专用源也声明过的域名，说明它同时有
广告和其他类型流量，保留，属于合理的跨列表重复。单看 Ads 时这类域名本来也不是
广告专用源带来的，删掉不改变五份列表合并后的拦截并集。

Helium 按各自对应的一份 Phishing/Malware 判断，不拿 Neon 的安全集去砍 Helium。
"""
from __future__ import annotations

from .helium import build_helium
from .optimize import optimize
from .rules import Kind, Parsed, parse_files

MIXED_SOURCE_KEYS = ('oisd_big', 'hagezi_pro', 'stevenblack')
PLAIN_MODS = frozenset({'all'})


def is_pure_block(rule) -> bool:
    return rule.kind is Kind.NET and (not rule.modifiers or rule.modifiers <= PLAIN_MODS)


def mixed_files(man, pkg_name: str) -> set[str]:
    pkg = man.packages[pkg_name]
    out = set()
    for key in MIXED_SOURCE_KEYS:
        if key not in pkg.sources:
            continue
        out.add(man.resolve(key, pkg_name).name)
    return out


def security_domains(man, edition: str) -> set[str]:
    """对应版本 Phishing / Malware 列表里实际保留下来的纯域名。"""
    suffix = '-Helium' if edition == 'Helium' else '-Neon'
    out: set[str] = set()
    for base in ('Phishing', 'Malware'):
        name = base + suffix
        if name not in man.packages:
            name = base
        if name not in man.packages:
            continue
        pkg = man.packages[name]
        parsed = parse_files(man.package_inputs(name))
        if pkg.builder == 'helium':
            parsed, _ = build_helium(parsed, None, generic_cosmetic=False)
        result = optimize(parsed)
        for rule in result.kept:
            if is_pure_block(rule):
                out.add(rule.domain)
    return out


def filter_ads(parsed: Parsed, kept: list, security: set[str],
               mixed: set[str]) -> tuple[list, int]:
    """返回 (保留下来的规则, 删掉的纯域名条数)。"""
    drop: set[str] = set()
    for rule in kept:
        if not is_pure_block(rule) or rule.domain not in security:
            continue
        srcs = parsed.domain_sources.get(rule.domain, set())
        if srcs and srcs <= mixed:
            drop.add(rule.domain)
    if not drop:
        return kept, 0
    kept2 = [r for r in kept
             if not (is_pure_block(r) and r.domain in drop)]
    return kept2, len(kept) - len(kept2)
