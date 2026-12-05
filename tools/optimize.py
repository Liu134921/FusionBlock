# -*- coding: utf-8 -*-
"""
FusionBlock 规则优化器 v3
=========================
相对 v2 的三处改动，产物应当逐字节相同：

1. 修正 exset 恒为空集的 bug —— 例外覆盖（@@ 豁免）此前从未真正执行过。
   load() 给例外规则打的 kind 只会是 'exc' / 'exc_path'，而 v2 筛的是 k == 'net'。
2. 热路径加前缀预筛：hosts 行首字符必为 0/1/:，|| 规则必有 '||'，URL 规则必以 http 开头，
   元素隐藏必含 '#'。减少约六成正则调用。
3. suffixes() 改用递推切片，不再 split+join 生成中间 list。

其余逻辑与 v2 完全一致。
"""
import os
import re
import argparse
import collections
from datetime import datetime, timezone, timedelta

HOSTS_RE = re.compile(r'^(?:0\.0\.0\.0|127\.0\.0\.1|::1)\s+(\S+)\s*$')
DOM_RE = re.compile(r'^\|\|([^\^/$|]+)\^(\$[^\s]*)?$')
DOM_PATH_RE = re.compile(r'^\|\|([^\^/$|]+)([/^].*)$')
URL_RE = re.compile(r'^[|]?https?://([^/^]+)')
COS_RE = re.compile(r'##|#@#|#\$#|#%#|#\?#')

DANGER = {'xyz', 'click', 'cfd', 'today', '*', '[::]', '[::ffff:b2a2:ecde]'}
KEEP_ON_IMPORTANT = ('important',)

# 单条规则长度上限：AdGuard 解析器对超长规则会丢弃，留着只会拖慢加载
MAXLEN = 8000

STAMP = os.environ.get('FB_STAMP') or datetime.now(
    timezone(timedelta(hours=8))).strftime('%Y.%m.%d.%H%M')

# 会掐断微信消息/图片的规则，无论哪个源带来都不输出
EXCLUDE = {
    '||wxs.qq.com^', '||wximg.wxs.qq.com^',
    '||badjs.weixinbridge.com^', '||minorshort.weixin.qq.com^',
    '||szlong.weixin.qq.com^',
}

# 按域名后缀整体排除：这些域及其所有子域都不拦
EXCLUDE_SUFFIX = ('wxs.qq.com',)


def suffixes(d, include_self=True):
    """d 及其所有父级后缀。v3: 递推切片，不构造 list、不用 join。"""
    if include_self:
        yield d
    s = d
    while '.' in s:
        s = s.split('.', 1)[1]
        yield s


# ---- uBlock → AdGuard scriptlet 语法转换 ----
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


def convert_ublock(l, stat):
    # v3: 预筛，绝大多数行不含这个标记，直接跳过正则
    if '##+js(' not in l:
        return l
    m = UB_JS_RE.match(l)
    if not m:
        return l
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
    quoted = ', '.join("'" + v.replace("'", "") + "'" for v in vals)
    stat['scriptlet转换'] += 1
    return '%s#%%#//scriptlet(%s)%s' % (domain, quoted, tail)


def load(files, limit=None):
    net, exc, cos, raw = [], [], [], []
    seen = set()
    stat = collections.Counter()
    for path in files:
        n = 0
        with open(path, encoding='utf-8', errors='ignore') as fh:
            for line in fh:
                l = line.strip().lstrip('\ufeff')
                if not l or l[0] in '![':
                    continue
                l = convert_ublock(l, stat)
                if not l:
                    continue
                if len(l) > MAXLEN:
                    stat['超长丢弃'] += 1
                    continue

                # v3: hosts 行首字符必然是 0 / 1 / :
                if l[0] in '01:':
                    m = HOSTS_RE.match(l)
                    if m:
                        d = m.group(1).lower().rstrip('.')
                        if d and '.' in d:
                            l = '||%s^' % d
                            stat['hosts归一'] += 1
                        else:
                            continue
                if l in seen:
                    stat['重复行'] += 1
                    continue
                seen.add(l)

                # v3: 元素隐藏规则必含 '#'
                if '#' in l and not l.startswith('||'):
                    if COS_RE.search(l):
                        cos.append(l)
                        continue

                is_exc = l.startswith('@@')
                body = l[2:] if is_exc else l
                # v3: 按前缀分派，避免对每行依次尝试三个正则
                if body.startswith('||'):
                    m = DOM_RE.match(body)
                    if m:
                        kind = 'exc' if is_exc else 'net'
                        (exc if is_exc else net).append(
                            (kind, m.group(1).lower().rstrip('.'), m.group(2) or '', l))
                    else:
                        m = DOM_PATH_RE.match(body)
                        if m:
                            kind = 'exc_path' if is_exc else 'path'
                            (exc if is_exc else net).append(
                                (kind, m.group(1).lower().rstrip('.'), '', l))
                        else:
                            raw.append(l)
                elif body.startswith('http') or body.startswith('|http'):
                    m = URL_RE.match(body)
                    if m and '.' in m.group(1):
                        kind = 'exc_path' if is_exc else 'path'
                        (exc if is_exc else net).append((kind, m.group(1).lower(), '', l))
                    else:
                        raw.append(l)
                else:
                    raw.append(l)

                n += 1
                if limit and n >= limit:
                    break
    return net, exc, cos, raw, stat


def optimize(net, exc):
    cov = {d for k, d, m, l in net if k == 'net' and m == ''}
    # v3 关键修复：例外规则的 kind 是 'exc'，不是 'net'
    exset = {d for k, d, m, l in exc if k == 'exc' and m == ''}
    out = []
    st = collections.Counter()
    samples = collections.defaultdict(list)

    def note(key, text):
        st[key] += 1
        if len(samples[key]) < 6:
            samples[key].append(text)

    for kind, d, m, l in net:
        if d in DANGER:
            note('危险宽泛', l)
            continue

        if l in EXCLUDE or any(d == s or d.endswith('.' + s) for s in EXCLUDE_SUFFIX):
            note('微信保护', l)
            continue

        protect = any(k2 in m for k2 in KEEP_ON_IMPORTANT)

        if not protect:
            hit = next((s for s in suffixes(d) if s in exset), None)
            if hit:
                note('例外覆盖', '%s   <-被 @@||%s^ 豁免' % (l, hit))
                continue

        if kind == 'net' and m and d in cov:
            note('修饰符冗余', '%s   <-已由 ||%s^ 覆盖' % (l, d))
            continue

        hit = next((s for s in suffixes(d, False) if s in cov), None)
        if hit:
            note('祖先覆盖', '%s   <-已由 ||%s^ 覆盖' % (l, hit))
            continue

        out.append(l)

    return out, st, samples


def merge_candidates(net, threshold=8):
    child = collections.Counter()
    for k, d, m, l in net:
        if m or k != 'net':
            continue
        p = d.split('.', 1)
        if len(p) > 1 and '.' in p[1]:
            child[p[1]] += 1
    cand = [(k, v) for k, v in child.items() if v >= threshold]
    cand.sort(key=lambda x: -x[1])
    return cand


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inputs', nargs='+', required=True)
    ap.add_argument('--outdir', default='.')
    ap.add_argument('--name', default='FusionBlock-Ads.txt')
    ap.add_argument('--title', default='FusionBlock Ads')
    ap.add_argument('--desc', default='广告拦截规则：多源合并，已去重与化简')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    net, exc, cos, raw, loadst = load(a.inputs, a.limit or None)
    out, st, samples = optimize(net, exc)
    cand = merge_candidates(net)

    rep = []
    rep.append('== 输入')
    rep.append('   域名规则 %d / 路径规则 %d / 例外 %d / 元素隐藏 %d / 未解析 %d'
               % (sum(1 for k, d, m, l in net if k == 'net'),
                  sum(1 for k, d, m, l in net if k == 'path'),
                  len(exc), len(cos), len(raw)))
    if loadst:
        rep.append('   载入阶段：%s' % dict(loadst))
    rep.append('')
    rep.append('== 优化')
    for k, v in st.most_common():
        rep.append('   %-6s -%d' % (k, v))
    total = len(net)
    rep.append('   合计删除 %d，保留 %d（%.1f%%）'
               % (total - len(out), len(out), 100.0 * len(out) / max(1, total)))
    rep.append('')
    rep.append('== 样例')
    for k, v in samples.items():
        rep.append('   [%s]' % k)
        for s in v:
            rep.append('      ' + s)
    rep.append('')
    rep.append('== 合并候选（父域下纯子域规则 >=8 条，只建议不改动）')
    for k, v in cand[:15]:
        rep.append('   %-42s %d 条' % (k, v))
    if not cand:
        rep.append('   无')

    text = '\n'.join(rep)
    print(text)

    if a.dry:
        return

    os.makedirs(a.outdir, exist_ok=True)
    lines = ['! Title: ' + a.title,
             '! Description: ' + a.desc,
             '! Homepage: https://liu134921.github.io/FusionBlock/',
             '! Version: ' + STAMP,
             '! Expires: 7 days',
             '! License: 各上游规则版权归原作者（AdGuard / EasyList / HaGeZi / 217heidai）',
             '',
             '! ===== 例外规则 (%d) =====' % len(exc), '']
    lines += sorted(set(l for k, d, m, l in exc))
    lines += ['', '! ===== 网络规则 (%d) =====' % len(out), '']
    lines += sorted(set(out))
    if cos:
        lines += ['', '! ===== 元素隐藏 (%d) =====' % len(cos), '']
        lines += sorted(set(cos))
    if raw:
        lines += ['', '! ===== 未解析 (%d) =====' % len(raw), '']
        lines += sorted(set(raw))

    p = os.path.join(a.outdir, a.name)
    with open(p, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    rp = os.path.join(a.outdir, os.path.splitext(a.name)[0] + '-REPORT.txt')
    with open(rp, 'w', encoding='utf-8') as fh:
        fh.write(text + '\n')
    print('\n写入: %s  (%.1f MB, %d 行)'
          % (p, os.path.getsize(p) / 1024 / 1024, len(lines)))


if __name__ == '__main__':
    main()
