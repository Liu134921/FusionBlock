# -*- coding: utf-8 -*-
"""优化报告渲染（纯文本，保持既有标题与计数锚点）。"""
from __future__ import annotations

from .optimize import OptResult
from .rules import Parsed


def render_optimize(parsed: Parsed, result: OptResult) -> str:
    net = parsed.net
    rep: list[str] = []
    rep.append('== 输入')
    rep.append('   域名规则 %d / 路径规则 %d / 例外 %d / 元素隐藏 %d / 原样保留 %d'
               % (len(parsed.net_domains), len(parsed.net_paths),
                  len(parsed.exc), len(parsed.cosmetic), len(parsed.raw)))
    if parsed.stats:
        rep.append('   载入阶段：%s' % dict(parsed.stats))
    rep.append('')

    rep.append('== 优化')
    for k, v in result.stats.most_common():
        rep.append('   %-6s -%d' % (k, v))
    total = len(net)
    rep.append('   合计删除 %d，保留网络规则 %d（%.1f%%，压缩前）'
               % (total - len(result.kept), len(result.kept),
                  100.0 * len(result.kept) / max(1, total)))
    rep.append('')

    rep.append('== 样例')
    for k, v in result.samples.items():
        rep.append('   [%s]' % k)
        for s in v:
            rep.append('      ' + s)
    rep.append('')

    rep.append('== 合并候选（父域下纯子域规则 >=8 条，只建议不改动）')
    for k, v in result.merge_candidates[:15]:
        rep.append('   %-42s %d 条' % (k, v))
    if not result.merge_candidates:
        rep.append('   无')
    return '\n'.join(rep)
