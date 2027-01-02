# -*- coding: utf-8 -*-
"""元素隐藏规则归并。

三件事，都是纯语法等价压缩：

1. 同一选择器散落在多个域：`a.com##.ad` + `b.com##.ad` -> `a.com,b.com##.ad`
2. 一批域共用的多个选择器：`a.com##.ad` + `a.com##.x` -> `a.com##.ad, .x`
3. 通用 `##` 选择器（无域名前缀）和 `##` 类型合并；被通用选择器覆盖的域名专用同选择器删掉。

第 2 步只处理普通 CSS 选择器的 `##`，因为这是一条 CSS 选择器列表；
带 AdGuard/uBO 专有扩展伪类的选择器不能随便拼。其它写法原样保留。

保守边界：
  * 带 `~` 反选的行不合并；
  * 通用规则只合并简单纯 CSS 选择器（#id / .class / tag 组合），语法不确定的原样保留；
  * 单行域名数超过 MAX_DOMAINS 拆块；单行字符超过 MAXLEN 拆块；
  * `#@#` 例外保持单独选择器写法；在 `#@#` 里出现过的选择器不并入逗号列表；
  * `#%#` / `#$#` / `#?#` 等非普通 CSS 写法不合并。
"""
from __future__ import annotations

import re

from .rules import MAXLEN

# 左侧域 + 分隔符 + 右侧内容。分隔符形如 ## / #@# / #%# / #$# / #?# / #@%# 等。
# left 允许为空，用来识别无域名前缀的通用规则 `##.ad` / `###id` / `#@#.ad`。
SPLIT_RE = re.compile(r'^(?P<left>[^#]*?)(?P<sep>#@?[$?%]*#)(?P<right>.+)$')

MAX_DOMAINS = 40

# 通用规则只收简单 CSS 选择器，避免把语法不确定的选择器塞进逗号列表导致整条失效。
_GENERIC_SIMPLE_RE = re.compile(r'^(?:[A-Za-z][A-Za-z0-9_-]*)?(?:[.#][A-Za-z0-9_-]+)+$')

# 这些选择器用了 AdGuard / uBO 扩展语法，拼成逗号列表会改变解析
_EXT_PSEUDO = (
    ':style(', ':contains(', ':has-text(', ':xpath(', ':matches-css', ':upward(',
    ':remove', ':watch-attr', ':min-text-length', ':others', ':if(', ':if-not(',
    ':matches-attr', ':matches-property', ':nth-ancestor', ':matches-path(',
    ':-abp-', ':matches-media', ':matches-descendants', '+js(',
)


def _safe_selector(sep: str, right: str) -> bool:
    if sep not in ('##', '#@#'):
        return False
    if not right or right[0] in '+^':
        return False
    if '{' in right or '}' in right:
        return False
    return not any(x in right for x in _EXT_PSEUDO)


def merge_cosmetic(lines: list[str]) -> tuple[list[str], dict[str, int]]:
    """返回 (归并后的行, 统计)。输入输出都保持稳定排序，方便 diff。"""
    per_selector: dict[tuple[str, str], set[str]] = {}
    generic_lines: list[tuple[str, str]] = []
    passthrough: list[str] = []
    except_selectors: set[str] = set()

    for line in lines:
        s = line.strip()
        m = SPLIT_RE.match(s)
        if not m:
            passthrough.append(s)
            continue
        left, sep, right = m.group('left'), m.group('sep'), m.group('right')
        domains = [d.strip() for d in left.split(',') if d.strip()]
        if sep == '#@#':
            except_selectors.add(right.strip())
        if not domains:
            if sep == '##' and right:
                generic_lines.append((s, right.strip()))
            else:
                passthrough.append(s)
            continue
        if any(d.startswith('~') for d in domains) or not right:
            passthrough.append(s)
            continue
        per_selector.setdefault((sep, right), set()).update(d.lower() for d in domains)

    generic_all = {right for _, right in generic_lines}
    generic_mergeable = sorted({
        right for _, right in generic_lines
        if right not in except_selectors and _GENERIC_SIMPLE_RE.match(right)
    })
    unmerged_generic = sorted({
        s for s, right in generic_lines
        if right in except_selectors or not _GENERIC_SIMPLE_RE.match(right)
    })

    # 先按选择器拼域名（保持原来的归并能力）
    per_left: dict[tuple[str, tuple[str, ...]], set[str]] = {}
    out: list[str] = list(passthrough) + unmerged_generic
    stats = {'in': len(lines), 'merged_groups': 0, 'saved': 0}
    for (sep, right), doms in per_selector.items():
        right_s = right.strip()
        # 通用 `##selector` 已经覆盖全站，域名专用同选择器可以删掉。
        # 有 `#@#` 例外的选择器保守处理，不删。
        if sep == '##' and right_s in generic_all and right_s not in except_selectors:
            continue
        ordered = sorted(doms)
        if len(ordered) > 1:
            stats['merged_groups'] += 1
        # #@# 例外保持单独选择器写法；任何在 #@# 里出现的正选择器也不能并入选择器列表，
        # 否则引擎按整条选择器匹配例外时会失效（实测 TSUrlFilter 如此）。
        safe = (
            sep == '##'
            and _safe_selector(sep, right)
            and right_s not in except_selectors
        )
        for i in range(0, len(ordered), MAX_DOMAINS):
            chunk = tuple(ordered[i:i + MAX_DOMAINS])
            if safe:
                per_left.setdefault((sep, chunk), set()).add(right)
            else:
                out.append(','.join(chunk) + sep + right)
    for (sep, doms), rights in per_left.items():
        prefix = ','.join(doms) + sep
        ordered = sorted(rights)
        cur: list[str] = []
        cur_len = len(prefix)
        for right in ordered:
            add = len(right) + (2 if cur else 0)
            if cur and cur_len + add > MAXLEN:
                out.append(prefix + ', '.join(cur))
                cur = []
                cur_len = len(prefix)
            cur.append(right)
            cur_len += len(right) + (2 if len(cur) > 1 else 0)
        if cur:
            out.append(prefix + ', '.join(cur))

    # 通用 `##` 规则按选择器列表合并；每行不超过 MAXLEN。
    cur: list[str] = []
    cur_len = 2
    for right in generic_mergeable:
        add = len(right) + (2 if cur else 0)
        if cur and cur_len + add > MAXLEN:
            out.append('##' + ', '.join(cur))
            cur = []
            cur_len = 2
        cur.append(right)
        cur_len += len(right) + (2 if len(cur) > 1 else 0)
    if cur:
        out.append('##' + ', '.join(cur))

    merged = sorted(set(out))
    stats['out'] = len(merged)
    stats['saved'] = max(0, stats['in'] - len(merged))
    return merged, stats
