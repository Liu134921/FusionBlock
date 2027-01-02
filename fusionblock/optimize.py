# -*- coding: utf-8 -*-
"""等价化简器：只做删除判定，不碰文件。

核心承诺：化简后 AdGuard 拦的东西一条不变，只是条目变少。
删除判定的顺序有语义，别调整（见 AGENTS.md「Equivalence Contract」）：

  危险宽泛 -> 微信保护 -> 例外覆盖 -> 修饰符冗余 -> 祖先覆盖

`$important` 规则跳过「例外覆盖」，因为 $important 能盖过 @@。
"""
from __future__ import annotations

import collections
from dataclasses import dataclass, field

from .rules import Kind, Parsed, Rule

# 只放会拦掉整个顶级后缀的写法（白名单式枚举，新增要有理由）
DANGER = frozenset({'xyz', 'click', 'cfd', 'today', '*', '[::]', '[::ffff:b2a2:ecde]'})

# 只删「整域拦」、保留子域规则：这些父域是 CDN 或静态资源池，整域拦会连图片一起废，
# 而它们的广告子域由子域规则单独管。有激进上游（GoodbyeAds 等）直接写父域整域。
ROOT_GUARD = {
    'alicdn.com': '淘宝/天猫图片与静态资源 CDN，整域拦会让商品图全挂',
}

# 会掐断微信消息/图片的规则，无论哪个源带来都不输出
EXCLUDE = frozenset({
    '||wxs.qq.com^', '||wximg.wxs.qq.com^',
    '||badjs.weixinbridge.com^', '||minorshort.weixin.qq.com^',
    '||szlong.weixin.qq.com^',
})

# 按域名后缀整体排除：这些域及其所有子域都不拦
EXCLUDE_SUFFIX = ('wxs.qq.com',)
WX_ROOT = EXCLUDE_SUFFIX[0]
WX_SUFFIX = '.' + WX_ROOT

# 带这个修饰符的规则能盖过 @@ 例外
KEEP_ON_IMPORTANT = 'important'

MERGE_THRESHOLD = 8


@dataclass
class OptResult:
    kept: list[Rule]
    stats: collections.Counter
    samples: dict[str, list[str]] = field(default_factory=dict)
    merge_candidates: list[tuple[str, int]] = field(default_factory=list)


def _scoped(rule: Rule) -> bool:
    """规则被限定在指定站点或 App 里，删了没别的规则接管，不算「危险宽泛」。"""
    return rule.has_prefix('domain=') or rule.has_prefix('app=')


def _wechat(rule: Rule) -> bool:
    d = rule.domain
    return (rule.raw in EXCLUDE
            or d == WX_ROOT or d.endswith(WX_SUFFIX))


def _hit_suffix(domain: str, table: set[str]) -> str | None:
    """从完整域名往上逐级查表，命中就返回；不构造 list、不建生成器。"""
    s = domain
    while True:
        if s in table:
            return s
        i = s.find('.')
        if i < 0:
            return None
        s = s[i + 1:]


def _hit_parent(domain: str, table: set[str]) -> str | None:
    """只看父级，不含自身。"""
    i = domain.find('.')
    if i < 0:
        return None
    return _hit_suffix(domain[i + 1:], table)


def _static_reason(rule: Rule, exset: set[str]) -> tuple[str, str] | None:
    """与「谁覆盖谁」无关的判定：跑一遍就够，不用随覆盖集合迭代。"""
    d, l = rule.domain, rule.raw

    if d in DANGER and not _scoped(rule):
        return '危险宽泛', l

    why = ROOT_GUARD.get(d)
    if why and rule.is_global_domain and not _scoped(rule):
        return '父域保护', '%s   <-%s' % (l, why)

    if _wechat(rule):
        return '微信保护', l

    if not rule.has(KEEP_ON_IMPORTANT):
        hit = _hit_suffix(d, exset)
        if hit:
            return '例外覆盖', '%s   <-被 @@||%s^ 豁免' % (l, hit)

    return None


# 路径规则只有这些纯拦截修饰符时，被同域整域拦截覆盖才是真冗余。
# redirect / removeparam / replace / csp / header 等会改变响应或 URL，不能删。
_PATH_BLOCK_MODS = frozenset({
    'all', 'script', 'image', 'stylesheet', 'xmlhttprequest', 'xhr', 'subdocument',
    'frame', 'document', 'doc', 'css', 'font', 'media', 'mp4', 'other', 'object',
    'ping', 'popup', 'third-party', 'first-party', '3p', '1p',
    '~script', '~image', '~stylesheet', '~xmlhttprequest', '~xhr', '~subdocument',
    '~frame', '~document', '~doc', '~css', '~font', '~media', '~mp4', '~other',
    '~object', '~ping', '~third-party', '~first-party', '~3p', '~1p',
})


def _path_block_only(rule: Rule) -> bool:
    """路径规则只做拦截、没有改响应/URL 的修饰符。"""
    for m in rule.modifiers:
        low = m.lower()
        if low in _PATH_BLOCK_MODS:
            continue
        if low.startswith('domain=') or low.startswith('app='):
            continue
        return False
    return True


def _covered_reason(rule: Rule, cov: set[str]) -> tuple[str, str] | None:
    """被更短的规则接管：修饰符冗余 / 路径冗余 / 祖先覆盖。"""
    d, l = rule.domain, rule.raw

    if rule.kind is Kind.NET and rule.modifiers and d in cov:
        return '修饰符冗余', '%s   <-已由 ||%s^ 覆盖' % (l, d)

    # 同域已经有整域拦截，纯拦截路径规则不会多拦任何请求。
    # $important 能盖过 @@，改响应/URL 的修饰符不能删，都跳过。
    if rule.kind is Kind.PATH and d in cov and _path_block_only(rule):
        return '路径冗余', '%s   <-已由 ||%s^ 整域覆盖' % (l, d)

    hit = _hit_parent(d, cov)
    if hit:
        return '祖先覆盖', '%s   <-已由 ||%s^ 覆盖' % (l, hit)

    return None


def _drop_reason(rule: Rule, cov: set[str], exset: set[str]) -> tuple[str, str] | None:
    """返回 (归类, 说明)；None 表示留下。顺序有语义，别调。"""
    return _static_reason(rule, exset) or _covered_reason(rule, cov)


def optimize(parsed: Parsed) -> OptResult:
    net, exc = parsed.net, parsed.exc

    exset = {r.domain for r in exc if r.kind is Kind.EXC and not r.modifiers}

    # 静态判定只依赖规则本身，先筛一遍；后面只反复算覆盖关系
    judged = [(_static_reason(r, exset), r) for r in net]
    alive = [(why, r) for why, r in judged if why is None]

    # 被删掉的规则不能继续当「覆盖者」：||x.com^ 被 @@ 删了，
    # 它的 $important 兄弟就该留下。所以要迭代到覆盖集合稳定。
    while True:
        cov = {r.domain for _, r in alive
               if r.kind is Kind.NET and not r.modifiers}
        kept = [(why, r) for why, r in alive if _covered_reason(r, cov) is None]
        if len(kept) == len(alive):
            break
        alive = kept

    cov = {r.domain for _, r in alive if r.kind is Kind.NET and not r.modifiers}
    st: collections.Counter = collections.Counter()
    samples: dict[str, list[str]] = collections.defaultdict(list)
    for why, rule in judged:
        why = why or _covered_reason(rule, cov)
        if not why:
            continue
        key, detail = why
        st[key] += 1
        if len(samples[key]) < 6:
            samples[key].append(detail)

    return OptResult(
        kept=[r for _, r in alive],
        stats=st,
        samples=dict(samples),
        merge_candidates=merge_candidates(net),
    )


def merge_candidates(net: list[Rule], threshold: int = MERGE_THRESHOLD) -> list[tuple[str, int]]:
    """父域下纯子域规则 >= threshold 条，只出报告不改动。

    子域合并成父域属于扩大拦截范围，会误杀（见 AGENTS.md「Data Facts」）。
    """
    child: collections.Counter = collections.Counter()
    for r in net:
        if r.modifiers or r.kind is not Kind.NET:
            continue
        p = r.domain.split('.', 1)
        if len(p) > 1 and '.' in p[1]:
            child[p[1]] += 1
    cand = [(k, v) for k, v in child.items() if v >= threshold]
    cand.sort(key=lambda x: -x[1])
    return cand
