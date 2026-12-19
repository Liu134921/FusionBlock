# -*- coding: utf-8 -*-
"""规则行的唯一解析入口。

优化、体检、导出三个消费者都必须走这里，否则对「这条规则拦了什么」的理解
会各自漂移 —— 历史上 exset 恒为空集的 bug 就是这么来的。

四类输入形态（上游混杂）：
  hosts      0.0.0.0 a.com / 127.0.0.1 a.com # 注释 / ::1 a.com
  纯域名     ||a.com^（可带 $修饰符）—— 拦 a.com 及所有子域
  路径类     ||a.com/path...   |https://a.com/x
  例外       @@ 前缀
"""
from __future__ import annotations

import collections
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

# 单条规则长度上限：AdGuard 解析器对超长规则会丢弃，留着只会拖慢加载
MAXLEN = 8000

# 行尾注释（ad-wars 风格 `127.0.0.1 a.com #-> 注释`）由调用方先截断再匹配
HOSTS_RE = re.compile(r'^(?:0\.0\.0\.0|127\.0\.0\.1|::1)\s+(\S+)\s*$')
# 纯域名（已小写、去尾点）：至少一个点，标签字符合法，无路径/通配/修饰符
BARE_DOMAIN_RE = re.compile(r'^(?:[a-z0-9](?:[a-z0-9_-]*[a-z0-9])?\.)+[a-z]{2,}$')
DOM_RE = re.compile(r'^\|\|([^\^/$|]+)\^(\$[^\s]*)?$')
DOM_PATH_RE = re.compile(r'^\|\|([^\^/$|]+)([/^].*)$')
URL_RE = re.compile(r'^[|]?https?://([^/^]+)')
COS_RE = re.compile(r'##|#@#|#\$#|#%#|#\?#')

# 元素隐藏的修饰记号，长的排前面，避免 '##' 先吃掉 '#@#'
COS_MARKERS = ('#@?#', '#@$#', '#@%#', '#@#', '#?#', '#$#', '#%#', '##')
# 能补成合法 AdGuard 语法的几种断法
FIX_NO_CARET = re.compile(r'^\|\|[a-z0-9._*-]+$')
FIX_LEAD_DOT = re.compile(r'^\.[a-z0-9.-]+\^')
FIX_BARE_IP = re.compile(r'^(\d{1,3}(?:\.\d{1,3}){3})\^?(\$[^$]*)?$')

# uBlock -> AdGuard scriptlet 语法
SCRIPTLET_MAP = {
    'acis': 'abort-current-inline-script',
    'abort-current-script': 'abort-current-inline-script',
    'set': 'set-constant',
    'set-constant': 'set-constant',
    'trusted-click-element': 'trusted-click-element',
    'trusted-set-attribute': 'trusted-set-attr',
    'json-prune': 'json-prune',
    'remove-class': 'remove-class',
    'remove-attr': 'remove-attr',
    'nowebrtc': 'nowebrtc',
    'prevent-fetch': 'prevent-fetch',
    'prevent-xhr': 'prevent-xhr',
    'window.open-defuser': 'prevent-window-open',
    'set-cookie': 'cookie-remover',
}
UB_JS_RE = re.compile(r'^(.*?)##\+js\(([^)]*)\)(.*)$')
# 路径规则尾部的修饰符：||a.com/x$important、…$replace=/a/b/,important
# 只接受由字母数字和 _ . ~ / = - , 组成的尾巴，别的当路径原样留着
TAIL_MOD_RE = re.compile(r'^[a-z0-9_.~/=,-]+$', re.I)


def norm_host(s: str) -> str:
    """域名统一成小写、去尾点的形式。"""
    return s.lower().rstrip('.')


def is_bare_domain(s: str) -> bool:
    return bool(BARE_DOMAIN_RE.match(s))


def suffixes(d: str, include_self: bool = True):
    """d 及其所有父级后缀，递推切片，不构造中间 list。"""
    if include_self:
        yield d
    s = d
    while '.' in s:
        s = s.split('.', 1)[1]
        yield s


def split_tail_modifiers(rest: str) -> tuple[str, frozenset[str]]:
    """把路径规则尾部的 `$important` 拆出来。拆不动就原样返回。"""
    if '$' not in rest:
        return rest, frozenset()
    head, _, tail = rest.rpartition('$')
    if not head or not tail:
        return rest, frozenset()
    if not all(TAIL_MOD_RE.match(tok) for tok in tail.split(',')):
        return rest, frozenset()
    return head, parse_modifiers('$' + tail)


def convert_raw(l: str) -> str | None:
    """把 uBO / hosts 里 AdGuard 也认的写法转过来，转不了返回 None。

    - `$network`：AdGuard 没有这个修饰符，去掉即可，其余修饰符不动
    - `@@/path` / `/path`：路径规则补 `*` 前缀，变成通配写法
    - `/正则/`：AdGuard 原生支持，原样保留
    """
    if '$$' in l:                       # uBO 的 $$script[...] 之类，没有对应语法
        return None
    if '$network' in l:
        head, sep, mods = l.partition('$')
        toks = [t for t in mods.split(',') if t and t != 'network']
        l = head + ('$' + ','.join(toks) if toks else '')
        if not l:
            return None
    if l.startswith('@@/'):
        return '@@*' + l[2:]
    if l.startswith('/'):
        if len(l) > 2 and l.endswith('/'):
            return l
        return '*' + l
    return None


def parse_modifiers(group: str | None) -> frozenset[str]:
    """`$third-party,important` -> {'third-party', 'important'}。"""
    if not group:
        return frozenset()
    body = group[1:] if group.startswith('$') else group
    return frozenset(x for x in body.split(',') if x)


class Kind(str, Enum):
    NET = 'net'            # 纯域名拦截，可带修饰符
    PATH = 'path'          # 路径 / URL 规则，只拦一个范围
    EXC = 'exc'            # 域名例外 @@||a.com^
    EXC_PATH = 'exc_path'  # 路径例外 @@||a.com/x


@dataclass(frozen=True, slots=True)
class Rule:
    kind: Kind
    domain: str
    modifiers: frozenset[str]
    raw: str
    source: str = ''

    @property
    def is_global_domain(self) -> bool:
        """不带修饰符的纯域名规则：拦该域及全部子域。"""
        return self.kind is Kind.NET and not self.modifiers

    def has(self, modifier: str) -> bool:
        return modifier in self.modifiers

    def has_prefix(self, prefix: str) -> bool:
        """`$domain=x.com` 这类带参数修饰符按前缀判断。"""
        return any(m.startswith(prefix) for m in self.modifiers)


@dataclass
class Parsed:
    net: list[Rule] = field(default_factory=list)
    exc: list[Rule] = field(default_factory=list)
    cosmetic: list[str] = field(default_factory=list)
    # 域名 -> 声明过它的源文件名集合（去重前统计，给 Lite 的跨源共识用）
    domain_sources: dict[str, set[str]] = field(default_factory=dict)
    raw: list[str] = field(default_factory=list)
    stats: collections.Counter = field(default_factory=collections.Counter)

    @property
    def net_domains(self) -> list[Rule]:
        return [r for r in self.net if r.kind is Kind.NET]

    @property
    def net_paths(self) -> list[Rule]:
        return [r for r in self.net if r.kind is Kind.PATH]


def convert_ublock(line: str, stat: collections.Counter) -> str:
    """`##+js(acis, X)` -> `#%#//scriptlet('abort-current-inline-script', 'X')`。"""
    if '##+js(' not in line:
        return line
    m = UB_JS_RE.match(line)
    if not m:
        return line
    domain, argstr, tail = m.group(1), m.group(2), m.group(3)
    parts = [a.strip() for a in argstr.split(',') if a.strip()]
    if not parts:
        stat['scriptlet丢弃'] += 1
        return ''
    mapped = SCRIPTLET_MAP.get(parts[0])
    if not mapped:
        stat['scriptlet未映射'] += 1
        return ''
    vals = [mapped] + parts[1:]
    quoted = ', '.join("'" + v.replace("'", '') + "'" for v in vals)
    stat['scriptlet转换'] += 1
    return '%s#%%#//scriptlet(%s)%s' % (domain, quoted, tail)


class Parser:
    """跨文件共享去重集合的流式解析器。"""

    def __init__(self, limit: int | None = None):
        self.parsed = Parsed()
        self.limit = limit
        self._seen: set[str] = set()

    def feed(self, path: Path | str, source: str | None = None) -> None:
        source = source or Path(path).name
        n = 0
        with open(path, encoding='utf-8', errors='ignore') as fh:
            for line in fh:
                consumed = self._line(line, source)
                if consumed:
                    n += 1
                if self.limit and n >= self.limit:
                    break

    def feed_text(self, text: str, source: str = '<text>') -> None:
        for line in text.splitlines(True):
            self._line(line, source)

    # ---------- 单行 ----------

    def _repair(self, l: str, st) -> str:
        """把常见的断写法补成 AdGuard 能认的形式；补不了的交给后面丢弃。"""
        if l.startswith('||'):
            if FIX_NO_CARET.match(l):
                st['语法修复'] += 1
                return l + '^'
            return l
        if l.startswith('.'):
            if FIX_LEAD_DOT.match(l):
                st['语法修复'] += 1
                return '||' + l[1:]
            return l
        m = FIX_BARE_IP.match(l)
        if m:
            st['语法修复'] += 1
            return '||%s^%s' % (m.group(1), m.group(2) or '')
        return l

    def _cosmetic_ok(self, l: str) -> bool | None:
        """True 留、False 语法错要丢、None 不是元素隐藏规则。"""
        i = l.find('#')
        if i < 0:
            return None
        rest = l[i:]
        marker = next((m for m in COS_MARKERS if rest.startswith(m)), None)
        if marker is None:
            return None
        if not rest[len(marker):].strip():
            return False
        if not l[:i]:
            # 无域名的 #?# / #$# / #%# / #@# AdGuard 不认，只有通用 ## 有效
            return marker == '##'
        return True

    def _keep_raw(self, l: str, st) -> None:
        """剩下的是没法归一的杂项：能转成 AdGuard 写法的转，转不了才丢。"""
        fixed = convert_raw(l)
        if fixed is None:
            st['语法丢弃'] += 1
            return
        if fixed != l:
            st['语法转换'] += 1
        self.parsed.raw.append(fixed)

    def _line(self, line: str, source: str) -> bool:
        st = self.parsed.stats
        l = line.strip()
        if not l:
            return False
        if l[0] == '\ufeff':
            l = l[1:]
        l = self._repair(l, st)
        if not l or l[0] in '![':
            return False
        if '##+js(' in l:
            l = convert_ublock(l, st)
            if not l:
                return False
        if len(l) > MAXLEN:
            st['超长丢弃'] += 1
            return False

        # hosts 行首字符必然是 0 / 1 / :
        if l[0] in '01:':
            m = HOSTS_RE.match(l)
            if m is None and '#' in l:
                m = HOSTS_RE.match(l.split('#', 1)[0].rstrip())
            if m:
                d = norm_host(m.group(1))
                if d and '.' in d:
                    l = '||%s^' % d
                    st['hosts归一'] += 1
                else:
                    return False

        # 纯域名行：跨源重复也要记来源，Lite 的跨源共识就靠这里
        if l.startswith('||') and l.endswith('^'):
            self.parsed.domain_sources.setdefault(l[2:-1], set()).add(source)

        if l in self._seen:
            st['重复行'] += 1
            return False
        self._seen.add(l)

        # 元素隐藏规则必含 '#'
        if '#' in l and not l.startswith('||'):
            ok = self._cosmetic_ok(l)
            if ok is True:
                self.parsed.cosmetic.append(l)
                return False
            if ok is False:
                st['语法丢弃'] += 1
                return False

        is_exc = l.startswith('@@')
        body = l[2:] if is_exc else l

        if body.startswith('||'):
            m = DOM_RE.match(body)
            if m:
                self._add_domain(m.group(1), parse_modifiers(m.group(2)),
                                 l, is_exc, source)
                return True
            m = DOM_PATH_RE.match(body)
            if m:
                path, mods = split_tail_modifiers(m.group(2))
                self._add_path(norm_host(m.group(1)), path, mods, l, is_exc, source)
                return True
            self._keep_raw(l, st)
            return True

        if (body.startswith('|http')
                or body[:8].lower().startswith(('http://', 'https://'))):
            m = URL_RE.match(body)
            if m and '.' in m.group(1):
                path, mods = split_tail_modifiers(body[m.end():])
                self._add_path(m.group(1).lower(), path, mods, l, is_exc, source)
            else:
                self._keep_raw(l, st)
            return True

        # 注释杂项 / 纯域名 / 通配符 / dnsmasq
        if l[0] == '#' or ' ' in l or '\t' in l:
            st['注释杂项'] += 1
            return False
        if l.startswith('*.'):
            cand, tag = [l[2:]], 'wildcard归一'
        elif l.startswith('address=/') and l.endswith('/'):
            cand, tag = l[9:-1].split('/'), 'dnsmasq归一'
        else:
            cand, tag = [l], '域名归一'

        forms = []
        for c in cand:
            c = norm_host(c)
            if not is_bare_domain(c):
                forms = None
                break
            forms.append('||%s^' % c)
        if not forms:
            self._keep_raw(l, st)
            return True
        for f in forms:
            dom = f[2:-1]
            self.parsed.domain_sources.setdefault(dom, set()).add(source)
            if f in self._seen:
                st['重复行'] += 1
                continue
            self._seen.add(f)
            st[tag] += 1
            self.parsed.net.append(Rule(Kind.NET, f[2:-1], frozenset(), f, source))
        return True

    def _add_domain(self, domain: str, modifiers: frozenset[str],
                    raw: str, is_exc: bool, source: str) -> None:
        rule = Rule(Kind.EXC if is_exc else Kind.NET,
                    norm_host(domain), modifiers, raw, source)
        if not is_exc:
            self.parsed.domain_sources.setdefault(rule.domain, set()).add(source)
        (self.parsed.exc if is_exc else self.parsed.net).append(rule)

    def _add_path(self, domain: str, path: str, modifiers: frozenset[str],
                  raw: str, is_exc: bool, source: str) -> None:
        rule = Rule(Kind.EXC_PATH if is_exc else Kind.PATH,
                    domain, modifiers, raw, source)
        (self.parsed.exc if is_exc else self.parsed.net).append(rule)


def parse_files(paths: list[Path | str], limit: int | None = None) -> Parsed:
    p = Parser(limit=limit)
    for path in paths:
        p.feed(path)
    return p.parsed


def parse_text(text: str, limit: int | None = None) -> Parsed:
    p = Parser(limit=limit)
    p.feed_text(text)
    return p.parsed
