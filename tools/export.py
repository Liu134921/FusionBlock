#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 AdGuard 产物导出成其它客户端能直接吃的格式。

只导**域名层**：`||a.com^` 这种纯域名规则。元素隐藏（`##`）、路径规则、带
`$修饰符` 的规则在别家工具里没有对应语义，直接跳过并计入报告。
例外规则（`@@`）同理——hosts / rule-set 表达能力有限，反向放行做不干净，
所以不导，宁可少拦也不放过用户。

五种目标格式，按用途分三档：
  **DNS 层**  dnsmasq `address=/a.com/#`          —— dnsmasq / AdGuard Home 直读
  **HOSTS**   hosts   `0.0.0.0 a.com`             —— AdAway / 各类 hosts 消费端
  **代理侧**  clash   `DOMAIN-SUFFIX,a.com,REJECT`（mihomo rule-provider yaml）
              surge   `DOMAIN-SUFFIX,a.com,REJECT`（rule-set，带 [Rule] 头）
              qx      `DOMAIN-SUFFIX,a.com,reject`（filter，带 [FILTER] 头）

用法：
  python3 tools/export.py --format dnsmasq --in FusionBlock-DNS.txt \
      --out exports/fusionblock-dnsmasq.conf --title "FusionBlock DNS"

排序输出，同一条源规则每次都得到同一行，diff 只反映真实变化。
"""
import argparse
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruleformat import DOM_RE, norm_host, is_bare_domain

STAMP = os.environ.get('FB_STAMP') or datetime.now(
    timezone(timedelta(hours=8))).strftime('%Y.%m.%d.%H%M')

# format -> (注释前缀, 头部行, 规则行模板)
FORMATS = {
    'dnsmasq': ('# ', '', 'address=/%s/#\n'),
    'hosts': ('# ', '', '0.0.0.0 %s\n'),
    'clash': ('# ', 'payload:\n', '  - DOMAIN-SUFFIX,%s,REJECT\n'),
    'surge': ('# ', '[Rule]\n', 'DOMAIN-SUFFIX,%s,REJECT\n'),
    'qx': ('# ', '[FILTER]\n', 'DOMAIN-SUFFIX,%s,reject\n'),
}


def collect(path):
    """从 AdGuard 产物里取可表达的纯域名，返回 (域名集合, 统计)。

    带 `$修饰符` 的域名规则一律不导：`$3p` 只拦第三方、`$redirect=` 是改写而不是
    拦截、`$badfilter` 干脆是「撤销别的规则」——在 hosts / rule-set 里都没有对应
    语义，硬导会把拦截范围改掉。宁少拦，不多拦。
    """
    domains, stat = set(), {'domain': 0, 'exception': 0, 'modified': 0,
                            'other': 0, 'comment': 0}
    with open(path, encoding='utf-8', errors='ignore') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            if line.startswith('!'):
                stat['comment'] += 1
                continue
            if line.startswith('@@'):
                stat['exception'] += 1
                continue
            m = DOM_RE.match(line)
            if m:
                host = norm_host(m.group(1))
                if m.group(2):
                    stat['modified'] += 1
                    continue
                if is_bare_domain(host):
                    domains.add(host)
                    stat['domain'] += 1
                    continue
            stat['other'] += 1
    return domains, stat


def write(fmt, domains, src, title, out):
    cmt, head, rule = FORMATS[fmt]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('%s%s（%s 导出）\n' % (cmt, title, fmt))
        fh.write('%s来源 %s · 版本 %s · %d 条\n' % (cmt, src, STAMP, len(domains)))
        fh.write('%s只含域名层：元素隐藏、路径规则、@@ 例外不导出（目标格式没有对应语义）\n' % cmt)
        fh.write('%s上游规则版权归各上游作者，本文件由 FusionBlock CI 生成\n\n' % cmt)
        fh.write(head)
        for d in sorted(domains):
            fh.write(rule % d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='src', required=True, help='AdGuard 产物路径')
    ap.add_argument('--out', required=True, help='导出目标路径')
    ap.add_argument('--format', required=True, choices=sorted(FORMATS))
    ap.add_argument('--title', default='FusionBlock')
    a = ap.parse_args()

    if not os.path.isfile(a.src):
        sys.exit('export: 找不到源产物 %s' % a.src)

    domains, stat = collect(a.src)
    if not domains:
        sys.exit('export: %s 里没解析出任何纯域名，源产物是不是坏了？' % a.src)
    write(a.format, domains, os.path.basename(a.src), a.title, a.out)

    print('[%s] 域名 %d / 跳过：例外 %d、带修饰符 %d、非域名规则 %d → %s'
          % (a.format, len(domains), stat['exception'], stat['modified'],
             stat['other'], a.out))


if __name__ == '__main__':
    main()
