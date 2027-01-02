# -*- coding: utf-8 -*-
"""把字节系 / B 站系的拦截规则改成按请求类型的空资源重定向。

直接拦死会让页面报错、播放器卡在广告位；重定向到 AdGuard 内置空资源
（noopjs / noopjson / 1x1-transparent.gif / noopmp4-1s / empty）后，
页面能拿到正常响应继续走流程。非拦截类修饰符（removeparam、empty 等）
原样保留，不参与转换。
"""
from __future__ import annotations

from .rules import Kind, Parsed, Rule, parse_modifiers

# 字节系 / B 站系域名后缀；短横线通配符域名同样按后缀匹配
BYTE_SUFFIXES = (
    'bytedance.com', 'bytedance.net', 'bytedance.org', 'bytedance.im',
    'bytedns.net', 'bytednsdoc.com',
    'byteimg.com', 'bytecdn.cn', 'bytegoofy.com', 'bytescm.com', 'byteicdn.com',
    'byteoversea.com', 'bytetos.com', 'ibytedtos.com', 'ibytecdn.cn', 'ibytecdn.com',
    'pstatp.com', 'ipstatp.com', 'snssdk.com', 'isnssdk.com', 'sgsnssdk.com',
    'toutiao.com', 'toutiaostatic.com', 'toutiaoimg.com', 'toutiaoapi.com', 'toutiaoyule.com',
    'douyin.com', 'douyincdn.com', 'douyinstatic.com', 'douyinvod.com', 'douyinpic.com',
    'ixigua.com', 'ixiguavideo.com', 'zjcdn.com', 'fqnovel.com',
    'amemv.com', 'zijieapi.com',
    'pglstatp-toutiao.com', 'pangolin-sdk-toutiao.com', 'pangle.io',
    'pangolin-sdk-toutiao1.com', 'pangolin-sdk-toutiao2.com',
    'pangolin-sdk-toutiao3.com', 'pangolin-sdk-toutiao4.com',
    'pangolin-sdk-toutiao5.com', 'pangolin-sdk-toutiao-b.com',
    'tiktokpangle.us', 'tiktokpangle-cdn-us.com',
)
BILI_SUFFIXES = (
    'bilibili.com', 'bilibili.cn', 'bilivideo.com', 'bilivideo.cn',
    'hdslb.com', 'biliapi.com', 'biliapi.net', 'biliimg.com',
    'biliapp.com', 'biliapp.net', 'bilicdn.com', 'biligame.com', 'b23.tv',
)
ECO_SUFFIXES = BYTE_SUFFIXES + BILI_SUFFIXES

# 请求类型 -> AdGuard 重定向资源；noopjson 返回 {}，empty 返回空响应
TYPE_REDIRECT = (
    ('media', 'noopmp4-1s'),
    ('script', 'noopjs'),
    ('stylesheet', 'noopcss'),
    ('image', '1x1-transparent.gif'),
    ('subdocument', 'noopframe'),
    ('xmlhttprequest', 'noopjson'),
    ('font', 'empty'),
    ('other', 'empty'),
    ('ping', 'empty'),
    ('document', 'empty'),
)
# 上游可能出现的别名 -> 规范类型（用于判断已有类型与否定类型）
TYPE_ALIAS = {
    'media': 'media', 'mp4': 'media',
    'script': 'script',
    'stylesheet': 'stylesheet',
    'image': 'image',
    'subdocument': 'subdocument', 'frame': 'subdocument',
    'xmlhttprequest': 'xmlhttprequest', 'xhr': 'xmlhttprequest',
    'font': 'font',
    'other': 'other', 'object': 'other',
    'ping': 'ping',
    'document': 'document', 'doc': 'document',
}
RESOURCE_BY_TYPE = dict(TYPE_REDIRECT)
# 非拦截语义修饰符：命中就整条跳过
SKIP_TOKENS = {
    'empty', 'badfilter', 'stealth', 'elemhide', 'generichide',
    'ghide', 'specifichide', 'jsinject', 'urlblock', 'content',
    'extension', 'hls', 'popup', 'websocket',
}
SKIP_PREFIXES = (
    'removeparam', 'removeheader', 'cookie', 'header=', 'replace=',
    'urltransform=', 'csp=', 'jsonprune', 'xmlprune', 'permissions=',
    'referrerpolicy=', 'redirect=', 'redirect-rule=',
)


def is_eco_domain(domain: str) -> bool:
    d = (domain or '').lower().rstrip('.')
    candidates = (d,)
    if '*' in d:
        w = d.replace('*', '').lstrip('.')
        if w and w != d:
            candidates = (d, w)
    for x in candidates:
        for s in ECO_SUFFIXES:
            if x == s or x.endswith('.' + s):
                return True
    return False


def _raw_parts(raw: str, has_mods: bool) -> tuple[str, list[str]]:
    """从原始行拆出 pattern 与按原顺序排列的修饰符 token。"""
    if '$' not in raw:
        return raw, []
    head, _, tail = raw.rpartition('$')
    if not head or not tail:
        return raw, []
    if not has_mods and '=' not in tail and '|' not in tail and '~' not in tail:
        return raw, []
    tokens: list[str] = []
    for tok in tail.split(','):
        if tok and tok not in tokens:
            tokens.append(tok)
    return head, tokens


def _should_skip(tokens: list[str]) -> bool:
    for tok in tokens:
        low = tok.lower()
        if low in SKIP_TOKENS:
            return True
        for p in SKIP_PREFIXES:
            if low.startswith(p):
                return True
    return False


def _is_type_token(tok: str) -> bool:
    low = tok.lower()
    if low.startswith('~'):
        low = low[1:]
    return low in TYPE_ALIAS


def _convert(rule: Rule) -> list[Rule]:
    if rule.kind not in (Kind.NET, Kind.PATH):
        return [rule]
    if not is_eco_domain(rule.domain):
        return [rule]
    base, tokens = _raw_parts(rule.raw, bool(rule.modifiers))
    if not tokens and rule.modifiers:
        tokens = sorted(rule.modifiers)
    if _should_skip(tokens):
        return [rule]

    # 分离内容类型 token 与其他修饰符；否定类型单独记录
    positive: list[str] = []
    negated: set[str] = set()
    others: list[str] = []
    for tok in tokens:
        low = tok.lower()
        if _is_type_token(low):
            if low.startswith('~'):
                negated.add(TYPE_ALIAS[low[1:]])
            else:
                positive.append(tok)
        else:
            others.append(tok)

    out: list[Rule] = []
    if positive:
        canon = TYPE_ALIAS[positive[0].lower()]
        res = RESOURCE_BY_TYPE[canon]
        mods = [t for t in tokens if t not in ('redirect=' + res,)]
        new_tokens = mods + ['redirect=' + res]
        base_raw = base
        raw = base_raw + '$' + ','.join(new_tokens)
        out.append(Rule(kind=rule.kind, domain=rule.domain,
                        modifiers=parse_modifiers('$' + ','.join(new_tokens)),
                        raw=raw, source=rule.source))
        return out

    # 没有正向类型：按全部未否定类型展开
    for typ, res in TYPE_REDIRECT:
        if typ in negated:
            continue
        new_tokens = others + [typ, 'redirect=' + res]
        raw = base + '$' + ','.join(new_tokens)
        out.append(Rule(kind=rule.kind, domain=rule.domain,
                        modifiers=parse_modifiers('$' + ','.join(new_tokens)),
                        raw=raw, source=rule.source))
    return out


def convert_rules(rules: list[Rule]) -> list[Rule]:
    """把已保留的规则展开成带 redirect 的规则（优化后调用，不改变原有删留判定）。"""
    out: list[Rule] = []
    for rule in rules:
        out.extend(_convert(rule))
    return out


def apply_redirects(parsed: Parsed) -> Parsed:
    """返回新的 Parsed：net 全部展开成带 redirect 的规则（测试用）。"""
    return Parsed(net=convert_rules(parsed.net), exc=parsed.exc, cosmetic=parsed.cosmetic,
                  domain_sources=parsed.domain_sources, raw=parsed.raw,
                  stats=parsed.stats)
