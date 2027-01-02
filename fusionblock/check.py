# -*- coding: utf-8 -*-
"""关键服务体检：拿一份「不能被拦」的域名清单去撞产物，找已知误杀。

判定只用纯域名规则：
  严重  该域名本身（或它的上级域）被纯域名规则拦 —— 服务直接不可用
  关注  它的某个子域被拦，且子域名看不出是广告统计
  轻微  它的某个子域被拦，子域名本身就是 ad/stat/track 这类
  已知功能域  子域是 clientlog / openmonitor 这类日志监控网关

路径规则（`||qq.com/path`）与 `$domain=` 限定规则不算全局拦截，不参与判定。
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .rules import Kind, Parsed

KEY = {
    '微信': ['weixin.qq.com', 'weixinbridge.com', 'servicewechat.com', 'wxs.qq.com',
             'wx.qq.com', 'wechat.com', 'weixin.qq.com.cn', 'mmsns.qpic.cn',
             'wx.qlogo.cn', 'mmbiz.qpic.cn', 'res.wx.qq.com', 'finder.video.qq.com'],
    'QQ': ['im.qq.com', 'qzone.qq.com', 'qpic.cn', 'qqmail.com'],
    '支付宝': ['alipay.com', 'alipayobjects.com', 'alipay.cn', 'mclient.alipay.com'],
    '淘宝天猫': ['taobao.com', 'tmall.com', 'alicdn.com'],
    '京东': ['jd.com', '360buyimg.com'],
    'B站': ['bilibili.com', 'bilivideo.com', 'hdslb.com'],
    '抖音': ['douyin.com', 'byteimg.com', 'amemv.com', 'douyinpic.com'],
    '字节登录': ['login.bytedance.com', 'sso.bytedance.com', 'passport.bytedance.com'],
    '阿里登录': ['login.alibaba.com', 'passport.alibaba.com', 'login.taobao.com',
                 'login.tmall.com', 'login.alipay.com'],
    '网易云': ['music.163.com', '126.net'],
    '高德地图': ['amap.com'],
    '系统服务': ['oplus.com', 'coloros.com', 'heytapmobi.com', 'heytap.com', 'oppomobile.com'],
    '小米': ['mi.com', 'xiaomi.com', 'xiaomi.net'],
    'vivo': ['vivo.com', 'vivo.com.cn'],
    '荣耀': ['honor.com', 'hihonor.com'],
    '支付': ['tenpay.com', 'unionpay.com'],
    '百度': ['open.baidu.com', 'ai.baidu.com', 'cloud.baidu.com', 'bce.baidu.com',
             'console.bce.baidu.com', 'g.baidu.com', 'lbsyun.baidu.com', 'passport.baidu.com',
             'aip.baidubce.com', 'qianfan.baidubce.com', 'static.tieba.baidu.com',
             'libs.baidu.com', 'anti-bot.baidu.com', 'sfp.safe.baidu.com',
             'httpdns.baidu.com', 'httpsdns.baidu.com', 'msite.baidu.com',
             'isite.baidu.com', 'qiao.baidu.com', 'anquan.baidu.com', 'shadu.baidu.com',
             'feed-image.baidu.com', 'paimgcdn-feed.baidu.com', 'suggestion.baidu.com'],
}
ADWORD = re.compile(
    r'(^|\.)(ad|ads|advert|adserver|adservice|stat|stats|track|tracker|log|logs|report|'
    r'analytics|ana|ping|beacon|click|monitor|metric|promo|marketing|mkt|sdk|event|'
    r'collect|crash|trace|gdt)(\.|$)', re.I)
# 国内厂商日志/监控网关特征：词中嵌入 adword 关键词的功能域（clientlog 等），
# 单列「已知功能域」，不再混进关注/轻微让人误读
FUNC_RE = re.compile(r'clientlog|openmonitor|loggw|metriclog|logproxy|logcollection', re.I)


@dataclass
class CheckResult:
    severe: list[tuple[str, str, str, list[str]]] = field(default_factory=list)
    watch: list[tuple[str, str, int, list[str]]] = field(default_factory=list)
    known_func: list[tuple[str, str, int]] = field(default_factory=list)
    minor: list[tuple[str, str, int]] = field(default_factory=list)
    plain_count: int = 0
    path_count: int = 0

    def counts(self) -> dict[str, int]:
        return {'severe': len(self.severe),
                'watch': len(self.watch),
                'known_func': len(self.known_func)}


RAW_DOM_RE = re.compile(r'^\|\|([a-z0-9.-]+)\^$', re.I)


def inspect(parsed: Parsed) -> CheckResult:
    plain: list[tuple[str, str]] = []
    pathy = 0
    net = parsed.net
    for r in net:
        if r.kind is not Kind.NET or r.has_prefix('domain='):
            pathy += 1
            continue
        plain.append((r.domain, r.raw))

    # 未解析行里也有 `||a.com^` 这种漏网形态，一并纳入体检，别让体检看不全
    for line in parsed.raw:
        m = RAW_DOM_RE.match(line.strip())
        if m:
            plain.append((m.group(1).lower(), line.strip()))

    doms = {d for d, _ in plain}
    # 只有不带任何修饰符的规则才是「整个域名被拦」；$third-party、$app= 只是有条件命中
    global_doms = {r.domain for r in net if r.is_global_domain}
    res = CheckResult(plain_count=len(doms), path_count=pathy)

    # 父域 -> 子域倒排，一遍建好；查「某域名的子域」不再逐条 endswith
    subs_of: dict[str, list[str]] = {}
    for d in doms:
        i = d.find('.')
        while i != -1:
            subs_of.setdefault(d[i + 1:], []).append(d)
            i = d.find('.', i + 1)

    # 每个域名留最多三条规则原文，报告里当样例
    sample: dict[str, list[str]] = {}
    for d, l in plain:
        got = sample.setdefault(d, [])
        if len(got) < 3:
            got.append(l)

    for svc, hosts in KEY.items():
        for h in hosts:
            parts = h.split('.')
            ancestors = ['.'.join(parts[i:]) for i in range(len(parts))]
            hit = [d for d in ancestors if d in global_doms]
            if hit:
                res.severe.append((svc, h, hit[0], sample.get(hit[0], [])[:3]))
                continue
            subs = subs_of.get(h, [])
            if subs:
                func = [d for d in subs if FUNC_RE.search(d)]
                non = [d for d in subs if d not in func and not ADWORD.search(d)]
                adv = [d for d in subs if d not in func and ADWORD.search(d)]
                if non:
                    lines: list[str] = []
                    for d in non:
                        lines.extend(sample.get(d, []))
                        if len(lines) >= 3:
                            break
                    res.watch.append((svc, h, len(non), lines[:3]))
                elif func:
                    res.known_func.append((svc, h, len(func)))
                elif adv:
                    res.minor.append((svc, h, len(adv)))
    return res


def render(name: str, res: CheckResult) -> str:
    out = ['体检对象: %s' % name,
           '纯域名拦截 %d 个 / 路径类规则 %d 条（路径类不参与判定）'
           % (res.plain_count, res.path_count), '']

    def dump(title: str, items, with_lines: bool = True) -> None:
        out.append('== %s (%d)' % (title, len(items)))
        for it in items:
            svc, h = it[0], it[1]
            if with_lines:
                out.append('   [%s] %s  <- %s' % (svc, h, it[2]))
                for l in it[3]:
                    out.append('        ' + l[:80])
            else:
                out.append('   [%s] %s  子域 %d 个' % (svc, h, it[2]))
        if not items:
            out.append('   无')
        out.append('')

    dump('严重：整个域名被拦', res.severe)
    dump('关注：有子域被拦且不像广告', res.watch)
    dump('已知功能域：日志/监控网关特征', res.known_func, with_lines=False)
    dump('轻微：只拦了广告类子域', res.minor, with_lines=False)
    return '\n'.join(out)


def _expand_to_lines(text: str) -> str:
    """把产物里的 `*$to=` 批量行展开回普通域名行，供独立体检解析。"""
    out: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        prefix = '@@*$to=' if s.startswith('@@*$to=') else ('*$to=' if s.startswith('*$to=') else '')
        if not prefix:
            out.append(line)
            continue
        body = s[len(prefix):]
        if ',' in body:
            doms, mods = body.split(',', 1)
        else:
            doms, mods = body, ''
        head = '@@||' if prefix.startswith('@@') else '||'
        tail = ('$' + mods) if mods else ''
        for d in doms.split('|'):
            if d:
                out.append('%s%s^%s' % (head, d, tail))
    return '\n'.join(out)


def check_file(product: Path | str, report_path: Path | str | None = None) -> tuple[CheckResult, str]:
    from .rules import parse_text
    product = Path(product)
    parsed = parse_text(_expand_to_lines(product.read_text(encoding='utf-8', errors='ignore')))
    res = inspect(parsed)
    text = render(product.name, res)
    if report_path is None:
        report_path = product.with_name(product.stem + '-CHECK.txt')
    from .output import atomic_write
    atomic_write(report_path, text + '\n')
    return res, text


# ---- latest.json 的计数解析（兼容只有报告文件的场景） ----

def counts_from_report(path: Path | str) -> dict[str, int | None]:
    text = Path(path).read_text(encoding='utf-8', errors='ignore')

    def pick(label: str):
        m = re.search(r'== %s.*?\((\d+)\)' % label, text)
        return int(m.group(1)) if m else None

    return {'severe': pick('严重'), 'watch': pick('关注'), 'known_func': pick('已知功能域')}
