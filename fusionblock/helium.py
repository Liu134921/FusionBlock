# -*- coding: utf-8 -*-
"""Helium：Normal 每一份列表都配一份对应的轻量版。

Helium 不是「四份合一」，也不是「Normal 减去 Helium」的差集——Ads 有 Ads 的 Helium，
Privacy 有 Privacy 的 Helium，各份独立，和同名的 Normal 二选一、不叠加。

三条写死的取舍（对所有 Helium 包一致）：

  1. **只留纯域名规则。** 路径规则、元素隐藏一律不出。低端设备的瓶颈是匹配次数和
     内存，域名层是 AdGuard 最省的那一层；路径规则还依赖 HTTPS 过滤才生效。
  2. **只有 Ads 的 Helium 按跨源共识筛。** Ads 是二十多个源叠出来的，一个域名至少被
     CONSENSUS 份上游同时拦才算核心，或者域名里有一级 label 整段就是广告词（`ads.`、
     `track.`、`sdk.`）——这类即便只有一个源收录，也是明确的广告基础设施。
     Privacy / Phishing / Annoyance 各自就是单一用途的专用源，没有「多源共识」可依，
     域名层全留，只砍非域名层。
  3. **域名级例外全留。** 无修饰符的 @@ 一共百来条，留着当安全网；少拦一层，
     多几条例外不心疼。
"""
from __future__ import annotations

import collections

from .rules import Kind, Parsed, Rule

# 域名里有一级 label 正好等于这些词，就是广告基础设施
AD_LABELS = frozenset({
    'ad', 'ads', 'advert', 'adserver', 'adservice', 'stat', 'stats', 'track',
    'tracker', 'log', 'logs', 'report', 'analytics', 'ana', 'ping', 'beacon',
    'click', 'monitor', 'metric', 'promo', 'marketing', 'mkt', 'sdk', 'event',
    'collect', 'crash', 'trace', 'gdt', 'dsp', 'ssp', 'adx',
})

# 一个广告域至少被几个上游同时拦，才算核心
CONSENSUS = 3

# `$all` 是 AdGuard 里「所有请求类型」的同义写法，等价于不带修饰符；
# malware-filter 整份都这么写，不认它 Phishing 的 Helium 会被剔成空文件
PLAIN_MODS = frozenset({'all'})


def _is_adword_domain(domain: str) -> bool:
    """域名里有整段等于广告词的 label，例如 ads.example.com、track.foo.net。"""
    labels = domain.split('.')[:-1]  # 去掉 TLD，只看主机标签
    return any(label in AD_LABELS for label in labels)


def build_helium(parsed: Parsed,
               ad_sources: frozenset[str] | None = None,
               generic_cosmetic: bool = False
               ) -> tuple[Parsed, collections.Counter]:
    """返回 (只含核心规则的 Parsed, 统计)。后续照常跑 optimize，安全规则一条不能少。

    ad_sources：属于 Ads 的源文件名集合。给了就按跨源共识筛 Ads 域名；
    None 表示这份 Helium 对应的是专用源（Privacy / Phishing / Annoyance），
    域名层全留、不做共识门槛。

    generic_cosmetic：Annoyance 专用。那份列表的本体就是元素隐藏，砍光只剩几百条
    域名等于废掉，所以留无域名前缀的通用规则（对所有站点生效的那批），
    带域名的长尾照样删。
    """
    st: collections.Counter = collections.Counter()

    core: set[str] = set()
    for domain, sources in parsed.domain_sources.items():
        if ad_sources is None:
            core.add(domain)
            st['专用源域名'] += 1
            continue
        from_ads = any(s in ad_sources for s in sources)
        if not from_ads:
            core.add(domain)
            st['专用源域名'] += 1
        elif len(sources) >= CONSENSUS:
            core.add(domain)
            st['跨源共识'] += 1
        elif _is_adword_domain(domain):
            core.add(domain)
            st['广告词域'] += 1

    # 父域已进 core 的子域不再单列，省行
    pruned = set()
    for d in core:
        parts = d.split('.')
        if any('.'.join(parts[i:]) in core for i in range(1, len(parts) - 1)):
            st['祖先覆盖'] += 1
            continue
        pruned.add(d)

    kept: list[Rule] = []
    for r in parsed.net:
        if r.kind is not Kind.NET or not (r.modifiers <= PLAIN_MODS):
            continue
        if r.domain in pruned:
            kept.append(r)

    # 域名级例外全留：轻量版省不了这几个字节，但少一条就是一次误杀
    exc: list[Rule] = []
    for r in parsed.exc:
        if r.kind is not Kind.EXC or not (r.modifiers <= PLAIN_MODS):
            continue
        exc.append(r)
        st['例外'] += 1

    cosmetic: list[str] = []
    if generic_cosmetic:
        for line in parsed.cosmetic:
            s = line.strip()
            if s.startswith('#'):   # 无域名前缀的通用规则
                cosmetic.append(s)
        st['通用元素隐藏'] = len(cosmetic)

    st['域名'] = len(pruned)
    return Parsed(net=kept, exc=exc, cosmetic=cosmetic,
                  domain_sources=parsed.domain_sources), st
