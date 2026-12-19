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
# uBO 的过程式写法：domain#$#proc arg arg
UB_PROC_RE = re.compile(r'^(.*?)#\$#([a-z][a-z0-9-]*)(:[a-z-]+)?(?:\s+(.*))?$')
# uBO 拿 HTML 里的脚本文本做匹配；AdGuard 对应 tag-content
HAS_TEXT_RE = re.compile(r'^(.*?)##\^script:has-text\((.*)\)$')

# uBO 的 #$# 过程名（上游出现过的全集）；不在这张表里的 #$# 是 CSS 注入
UBO_PROCS = frozenset({
    'hide-if-matches-xpath', 'abort-on-property-read', 'abort-current-inline-script',
    'override-property-read', 'abort-on-property-write', 'replace-fetch-response',
    'prevent-listener', 'replace-outbound-value', 'hide-if-contains', 'json-prune',
    'hide-if-contains-visible-text', 'replace-argument', 'prevent-element-src-loading',
    'prevent-window-open', 'json-override', 'simulate-mouse-event', 'timer-override',
    'cookie-remover', 'replace-xhr-response', 'race', 'hide-if-canvas-contains',
    'skip-video', 'abort-on-iframe-property-read', 'hide-if-contains-and-matches-style',
    'event-override', 'hide-if-has-and-matches-style', 'hide-if-shadow-contains',
    'blob-override', 'strip-fetch-query-parameter', 'array-override',
    'tmp-empty-gam-response', 'abort-on-iframe-property-write', 'use-blob', 'map-override',
})

# AdGuard 脚本库里确实存在同名实现的过程（其余 uBO 私有过程没有对应物）
ADG_PROCS = frozenset({
    'abort-on-property-read', 'abort-on-property-write', 'abort-current-inline-script',
    'json-prune', 'prevent-element-src-loading', 'prevent-window-open',
})

# AdGuard 脚本库里的过程名（AdguardTeam/Scriptlets 的源文件名，去掉 index 等非过程项）
ADG_SCRIPTLETS = frozenset("""
abort-current-inline-script abort-on-property-read abort-on-property-write abort-on-stack-trace
adjust-setinterval adjust-settimeout adobe-analytics adobe-tags adobe-target adobe-visitor
amazon-apstag call-nothrow chartbeat close-window cxense debug-current-inline-script
debug-on-property-read debug-on-property-write didomi-loader dir-string disable-newtab-links
evaldata-prune fingerprintjs2 fingerprintjs3 freewheel-admanager gemius google-analytics
google-analytics-ga google-ima3 google-ima3-dai googlesyndication-adsbygoogle
googletagservices-gpt hide-in-shadow-dom href-sanitizer inject-css-in-shadow-dom jad
json-prune json-prune-fetch-response json-prune-xhr-response kameleoon log log-addeventlistener
log-eval log-on-stack-trace m3u-prune matomo metrika-yandex-tag metrika-yandex-watch
naver-wcslog no-protected-audience no-topics noeval nowebrtc optimizely pardot-1.0
piano-analytics prebid prevent-addeventlistener prevent-adfly prevent-bab prevent-canvas
prevent-constructor prevent-element-src-loading prevent-eval-if prevent-fab-3.2.0
prevent-fetch prevent-innerhtml prevent-navigation prevent-popads-net prevent-refresh
prevent-requestanimationframe prevent-setinterval prevent-settimeout prevent-window-open
prevent-xhr remove-attr remove-class remove-cookie remove-in-shadow-dom remove-node-text
remove-request-query-parameter scorecardresearch-beacon sensors-analytics set-attr
set-constant set-cookie set-cookie-reload set-local-storage-item set-popads-dummy
set-session-storage-item spoof-css trusted-click-element trusted-create-element
trusted-dispatch-event trusted-json-set trusted-json-set-fetch-response
trusted-json-set-xhr-response trusted-prevent-xhr trusted-prune-inbound-object
trusted-replace-argument trusted-replace-fetch-response trusted-replace-node-text
trusted-replace-outbound-text trusted-replace-xhr-response trusted-set-attr
trusted-set-constant trusted-set-cookie trusted-set-cookie-reload
trusted-set-local-storage-item trusted-set-session-storage-item
trusted-suppress-native-method vwo wurfl xml-prune
""".split())

# uBO 的简写 -> AdGuard 过程名（目标必须真在 ADG_SCRIPTLETS 里）
SCRIPTLET_MAP = {
    'acis': 'abort-current-inline-script',
    'abort-current-script': 'abort-current-inline-script',
    'aopr': 'abort-on-property-read',
    'aopw': 'abort-on-property-write',
    'set': 'set-constant',
    'set-constant': 'set-constant',
    'trusted-click-element': 'trusted-click-element',
    'trusted-set-attribute': 'trusted-set-attr',
    'json-prune': 'json-prune',
    'remove-class': 'remove-class',
    'remove-attr': 'remove-attr',
    'nowebrtc': 'nowebrtc',
    'noeval': 'noeval',
    'prevent-fetch': 'prevent-fetch',
    'prevent-xhr': 'prevent-xhr',
    'window.open-defuser': 'prevent-window-open',
    'set-cookie': 'set-cookie',
    'remove-cookie': 'remove-cookie',
    'json-prune-fetch-response': 'json-prune-fetch-response',
    'json-prune-xhr-response': 'json-prune-xhr-response',
    'log': 'log',
    'spoof-css': 'spoof-css',
    'href-sanitizer': 'href-sanitizer',
    'trusted-replace-node-text': 'trusted-replace-node-text',
}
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


def _split_args(s: str) -> list[str] | None:
    """空格分参数，引号内的空格不算；带引号/逗号的值拆不干净就放弃。"""
    out, cur, q = [], [], None
    for ch in s:
        if q:
            if ch == q:
                q = None
            else:
                cur.append(ch)
        elif ch in '\'"':
            q = ch
        elif ch.isspace():
            if cur:
                out.append(''.join(cur))
                cur = []
        else:
            cur.append(ch)
    if q or cur and any(c in ''.join(cur) for c in '\'"'):
        return out if out else None
    if cur:
        out.append(''.join(cur))
    return out


def convert_proc(line: str, stat) -> str:
    """`domain#$#proc a b` -> `domain#%#//scriptlet('proc', 'a', 'b')`。

    CSS 注入（`#$#sel { ... }`）和过程名不在 uBO 表里的一律原样放过；
    AdGuard 没有同名实现的过程，或一条里塞多个过程（`;` 分隔）的，只能丢。
    """
    m = UB_PROC_RE.match(line)
    if not m:
        if '{' in line:                  # CSS 注入
            return line
        stat['uBO过程丢弃'] += 1
        return ''
    domain, proc, _flag, args = m.group(1), m.group(2), m.group(3), (m.group(4) or '').strip()
    if proc not in UBO_PROCS:
        if ';' in args and '{' not in args:
            stat['uBO过程丢弃'] += 1
            return ''
        return line                     # CSS 注入
    if line.startswith('#@') or '#@$#' in line or ';' in args:
        stat['uBO过程丢弃'] += 1
        return ''
    if proc not in ADG_PROCS:
        stat['uBO过程丢弃'] += 1
        return ''
    vals = [proc] + (_split_args(args) or [])
    stat['uBO过程转换'] += 1
    return '%s#%%#//scriptlet(%s)' % (
        domain, ', '.join("'" + v + "'" for v in vals))


ARG = r"(?:[^'\\]|\\.)*"
# AdGuard 的 scriptlet 注入写法：一律单引号，参数用逗号分隔
SCRIPTLET_RE = re.compile(r"^[^#]+#%#//scriptlet\('" + ARG + r"'(?:, '" + ARG + r"')*\)$")


SCRIPTLET_NAME_RE = re.compile(r"//scriptlet\('([^']*)'")


def scriptlet_ok(line: str) -> bool:
    """写法要合规，过程名也得是 AdGuard 真有的，否则这行是死规则。"""
    if SCRIPTLET_RE.match(line) is None:
        return False
    m = SCRIPTLET_NAME_RE.search(line)
    if not m:
        return False
    name = m.group(1)
    if name.startswith('ubo-'):
        name = name[4:]
    return name in ADG_SCRIPTLETS


def convert_has_text(line: str, stat) -> str:
    """`domain##^script:has-text(X)` -> `domain$$script[tag-content="X"]`。"""
    m = HAS_TEXT_RE.match(line)
    if not m:
        stat['uBO过程丢弃'] += 1
        return ''
    domain, body = m.group(1), m.group(2)
    if '"' in body or not body.strip():
        stat['uBO过程丢弃'] += 1
        return ''
    stat['uBO过程转换'] += 1
    return '%s$$script[tag-content="%s"]' % (domain, body)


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


def _js_args(s: str) -> list[str] | None:
    """按逗号切 uBO 的过程参数，引号和正则里的逗号不算分隔。"""
    out, cur, q, esc = [], [], None, False
    for ch in s:
        if esc:
            cur.append(ch)
            esc = False
            continue
        if ch == '\\':
            cur.append(ch)
            esc = True
            continue
        if q:
            if ch == q:
                q = None
            cur.append(ch)
            continue
        if ch in '\'"/':
            q = ch
            cur.append(ch)
            continue
        if ch == ',':
            out.append(''.join(cur))
            cur = []
            continue
        cur.append(ch)
    if q:
        return None
    out.append(''.join(cur))
    return [a.strip() for a in out]


def convert_ublock(line: str, stat: collections.Counter) -> str:
    """`##+js(acis, X)` -> `#%#//scriptlet('abort-current-inline-script', 'X')`。"""
    i = line.find('##+js(')
    if i < 0:
        return line
    head, body = line[:i], line[i + 6:]
    j = body.rfind(')')
    if j < 0:
        return line
    tail, body = body[j + 1:], body[:j]
    parts = _js_args(body)
    if not parts or not parts[0]:
        stat['scriptlet丢弃'] += 1
        return ''
    mapped = SCRIPTLET_MAP.get(parts[0])
    if not mapped or mapped not in ADG_SCRIPTLETS:
        stat['scriptlet未映射'] += 1
        return ''
    vals = [mapped] + [p.strip('\'"') for p in parts[1:]]
    if any("'" in v for v in vals):
        stat['scriptlet丢弃'] += 1
        return ''
    stat['scriptlet转换'] += 1
    return '%s#%%#//scriptlet(%s)%s' % (
        head, ', '.join("'" + v + "'" for v in vals), tail)


def _split_args(s: str) -> list[str] | None:
    """空格分参数，引号内的空格不算；带引号/逗号的值拆不干净就放弃。"""
    out, cur, q = [], [], None
    for ch in s:
        if q:
            if ch == q:
                q = None
            else:
                cur.append(ch)
        elif ch in '\'"':
            q = ch
        elif ch.isspace():
            if cur:
                out.append(''.join(cur))
                cur = []
        else:
            cur.append(ch)
    if q or cur and any(c in ''.join(cur) for c in '\'"'):
        return out if out else None
    if cur:
        out.append(''.join(cur))
    return out


def convert_proc(line: str, stat) -> str:
    """`domain#$#proc a b` -> `domain#%#//scriptlet('proc', 'a', 'b')`。

    CSS 注入（`#$#sel { ... }`）和过程名不在 uBO 表里的一律原样放过；
    AdGuard 没有同名实现的过程，或一条里塞多个过程（`;` 分隔）的，只能丢。
    """
    m = UB_PROC_RE.match(line)
    if not m:
        if '{' in line:                  # CSS 注入
            return line
        stat['uBO过程丢弃'] += 1
        return ''
    domain, proc, _flag, args = m.group(1), m.group(2), m.group(3), (m.group(4) or '').strip()
    if proc not in UBO_PROCS:
        if ';' in args and '{' not in args:
            stat['uBO过程丢弃'] += 1
            return ''
        return line                     # CSS 注入
    if line.startswith('#@') or '#@$#' in line or ';' in args:
        stat['uBO过程丢弃'] += 1
        return ''
    if proc not in ADG_PROCS:
        stat['uBO过程丢弃'] += 1
        return ''
    vals = [proc] + (_split_args(args) or [])
    stat['uBO过程转换'] += 1
    return '%s#%%#//scriptlet(%s)' % (
        domain, ', '.join("'" + v + "'" for v in vals))


ARG = r"(?:[^'\\]|\\.)*"
# AdGuard 的 scriptlet 注入写法：一律单引号，参数用逗号分隔
SCRIPTLET_RE = re.compile(r"^[^#]+#%#//scriptlet\('" + ARG + r"'(?:, '" + ARG + r"')*\)$")


SCRIPTLET_NAME_RE = re.compile(r"//scriptlet\('([^']*)'")


def scriptlet_ok(line: str) -> bool:
    """写法要合规，过程名也得是 AdGuard 真有的，否则这行是死规则。"""
    if SCRIPTLET_RE.match(line) is None:
        return False
    m = SCRIPTLET_NAME_RE.search(line)
    if not m:
        return False
    name = m.group(1)
    if name.startswith('ubo-'):
        name = name[4:]
    return name in ADG_SCRIPTLETS


def convert_has_text(line: str, stat) -> str:
    """`domain##^script:has-text(X)` -> `domain$$script[tag-content="X"]`。"""
    m = HAS_TEXT_RE.match(line)
    if not m:
        stat['uBO过程丢弃'] += 1
        return ''
    domain, body = m.group(1), m.group(2)
    if '"' in body or not body.strip():
        stat['uBO过程丢弃'] += 1
        return ''
    stat['uBO过程转换'] += 1
    return '%s$$script[tag-content="%s"]' % (domain, body)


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

    def _cosmetic_ok(self, l: str) -> bool | None:
        """True 留、False 语法错要丢、None 不是元素隐藏规则。"""
        i = l.find('#')
        if i < 0:
            return None
        rest = l[i:]
        marker = next((m for m in COS_MARKERS if rest.startswith(m)), None)
        if marker is None:
            return None
        return bool(rest[len(marker):].strip())

    def _keep_raw(self, l: str, st) -> None:
        """归不了类的原样留着：AdGuard 解析器认得，动它反而改变语义。"""
        head = l.split('$', 1)[0]
        if ' ' in head or '\t' in head:      # 上游把注释糊进图案了，凑不成规则
            st['注释杂项'] += 1
            return
        self.parsed.raw.append(l)

    def _line(self, line: str, source: str) -> bool:
        st = self.parsed.stats
        l = line.strip()
        if not l:
            return False
        if l[0] == '\ufeff':
            l = l[1:]
        if not l or l[0] in '![':
            return False
        if '##+js(' in l:
            l = convert_ublock(l, st)
            if not l:
                return False
        if '#$#' in l:
            l = convert_proc(l, st)
            if not l:
                return False
        if '##^' in l:
            l = convert_has_text(l, st)          # 只有 script:has-text 有等价写法
            if not l:
                return False
        if '#@#+js(' in l or '#@$#' in l or '#@#^' in l:
            st['uBO过程丢弃'] += 1
            return False
        if '//scriptlet(' in l and not scriptlet_ok(l):
            st['scriptlet丢弃'] += 1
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
                if any(c.isspace() for c in path):   # 路径里混进注释，不是规则
                    st['注释杂项'] += 1
                    return False
                self._add_path(norm_host(m.group(1)), path, mods, l, is_exc, source)
                return True
            self._keep_raw(l, st)
            return True

        if (body.startswith('|http')
                or body[:8].lower().startswith(('http://', 'https://'))):
            m = URL_RE.match(body)
            if m and '.' in m.group(1):
                path, mods = split_tail_modifiers(body[m.end():])
                if any(c.isspace() for c in path):
                    st['注释杂项'] += 1
                    return False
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
