# -*- coding: utf-8 -*-
"""用 AdGuard 的 $to 修饰符批量合并纯域名规则。

`||a.com^` 和 `*$to=a.com` 拦的是同一批请求：目标域名是 a.com 或其子域。
把同一类规则的目标域名塞进一条 `$to=` 列表，语义不变，但几千条规则能压成一行。
只碰：

  * 无修饰符的纯域名拦截规则 `||domain^`
  * 无路径、域名合法的纯域名例外规则 `@@||domain^$modifier`
  * 没有被 `$badfilter` 取消的域名（badfilter 按整条规则文本匹配，改了名字就取消不了）

其它规则（带参数、路径、通配符域名、IP、异常长行）原样保留。
"""
from __future__ import annotations

import re

from .rules import MAXLEN, Kind, Parsed, Rule, norm_host

# `$to=` 里的 regular_domain：ASCII 标签、至少两段、不把 IP 和通配符域名塞进去
_MAX_TOTAL = 253
_BAD_SUFFIX_TOKENS = (
    'denyallow=', 'to=', 'badfilter', 'domain=', 'app=', 'replace=', 'cookie=',
    'removeparam', 'csp=', 'header=', 'method=', 'client=', 'ctag=', 'dnsrewrite',
    'redirect=', 'referrerpolicy', 'permissions=', 'urltransform',
)
_BADFILTER_NET_RE = re.compile(r'^\|\|([^\^/$|]+)\^\$badfilter$')
_BADFILTER_EXC_RE = re.compile(r'^@@\|\|([^\^/$|]+)\^\$badfilter$')
_PURE_EXC_RE = re.compile(r'^@@\|\|([^\^/$|]+)\^(\$[^\s]*)?$')


def is_batchable_domain(domain: str) -> bool:
    """能用 $to 的普通域名：不要通配符、IP、下划线，至少有一个字母。"""
    if not domain or len(domain) > _MAX_TOTAL or '.' not in domain:
        return False
    labels = domain.split('.')
    if len(labels) < 2:
        return False
    has_alpha = False
    for lab in labels:
        if not lab or len(lab) > 63:
            return False
        if not (lab[0].isalnum() and lab[-1].isalnum()):
            return False
        for ch in lab:
            if not (ch.isascii() and (ch.isalnum() or ch == '-')):
                return False
                break
            if 'a' <= ch <= 'z':
                has_alpha = True
    return has_alpha


def _pack_lines(domains: list[str], prefix: str, suffix: str, original) -> list[str]:
    """把域名按排序贪心装箱，单行不超过 AdGuard 的规则长度上限；单个域名回退原写法。"""
    items = sorted(set(domains))
    lines: list[str] = []
    cur: list[str] = []
    cur_len = len(prefix) + len(suffix)
    for item in items:
        add = len(item) + (1 if cur else 0)
        if cur and cur_len + add > MAXLEN:
            if len(cur) == 1:
                lines.append(original(cur[0]))
            else:
                lines.append(prefix + '|'.join(cur) + suffix)
            cur = []
            cur_len = len(prefix) + len(suffix)
        cur.append(item)
        cur_len += len(item) + (1 if len(cur) > 1 else 0)
    if cur:
        if len(cur) == 1:
            lines.append(original(cur[0]))
        else:
            lines.append(prefix + '|'.join(cur) + suffix)
    return lines


def _badfilter_domains(parsed: Parsed) -> tuple[set[str], set[str]]:
    bad_net: set[str] = set()
    bad_exc: set[str] = set()
    raws = [r.raw for r in parsed.net] + [r.raw for r in parsed.exc] + list(parsed.raw)
    for raw in raws:
        m = _BADFILTER_NET_RE.match(raw)
        if m:
            bad_net.add(norm_host(m.group(1)))
        m = _BADFILTER_EXC_RE.match(raw)
        if m:
            bad_exc.add(norm_host(m.group(1)))
    return bad_net, bad_exc


def compress_network_lines(parsed: Parsed, kept: list[Rule]) -> list[str]:
    """返回网络规则段的行。纯域名规则批量走 *$to=，其余原样。"""
    bad_net, _ = _badfilter_domains(parsed)
    batched: list[str] = []
    out: list[str] = []
    for rule in kept:
        if (rule.kind is Kind.NET and not rule.modifiers
                and rule.raw == '||%s^' % rule.domain
                and rule.domain not in bad_net
                and is_batchable_domain(rule.domain)):
            batched.append(rule.domain)
        else:
            out.append(rule.raw)
    out.extend(_pack_lines(batched, '*$to=', '', lambda d: '||%s^' % d))
    return sorted(set(out))


def compress_exception_lines(parsed: Parsed) -> list[str]:
    """返回例外规则段的行。无路径的纯域名例外按修饰符分组走 @@*$to=。"""
    _, bad_exc = _badfilter_domains(parsed)
    groups: dict[str, list[str]] = {}
    out: list[str] = []
    for rule in parsed.exc:
        raw = rule.raw
        m = _PURE_EXC_RE.match(raw)
        if not m:
            out.append(raw)
            continue
        domain = m.group(1)
        suffix = m.group(2) or ''
        if (domain != norm_host(domain) or domain != rule.domain
                or not is_batchable_domain(domain)
                or domain in bad_exc
                or any(x in suffix for x in _BAD_SUFFIX_TOKENS)):
            out.append(raw)
            continue
        groups.setdefault(suffix, []).append(domain)
    for suffix, domains in groups.items():
        mods = suffix[1:] if suffix.startswith('$') else suffix
        sfx = (',' + mods) if mods else ''

        def original(d: str, s=suffix) -> str:
            return '@@||%s^%s' % (d, s)

        out.extend(_pack_lines(domains, '@@*$to=', sfx, original))
    return sorted(set(out))
