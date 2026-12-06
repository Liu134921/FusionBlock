#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 latest.json —— 最新构建摘要，供 README 徽章和文档站 /dev/report 读取。

原先这段是 build.yml 里内嵌的 35 行 heredoc，本地跑不到、也没法测。
包清单和体检范围都从 manifest.json 取，加产物不用改这里。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import manifest as M


def stamp_of(name):
    with open(name, encoding='utf-8') as fh:
        for line in fh:
            m = re.match(r'! Version: (.+)', line)
            if m:
                return m.group(1).strip()
    return ''


def count_lines(path):
    with open(path, encoding='utf-8', errors='ignore') as fh:
        return sum(1 for _ in fh)


def check_counts(path):
    txt = open(path, encoding='utf-8').read()

    def pick(label):
        m = re.search(r'== %s.*?\((\d+)\)' % label, txt)
        return int(m.group(1)) if m else None

    return dict(severe=pick('严重'), watch=pick('关注'), known_func=pick('已知功能域'))


def main():
    man = M.load()
    pkgs = man['packages']
    out = {n: os.path.join(M.ROOT, M.out_name(n)) for n in pkgs}
    missing = [os.path.basename(f) for f in out.values() if not os.path.isfile(f)]
    if missing:
        sys.exit('latest.json: 缺产物 %s —— 先跑 tools/build.sh' % ' '.join(missing))

    data = {'version': stamp_of(out['Ads']), 'files': {}, 'check': {}}
    for name, path in out.items():
        data['files'][name] = {'lines': count_lines(path),
                               'mb': round(os.path.getsize(path) / 1048576, 2)}
    for name in pkgs:
        path = os.path.join(M.ROOT, 'reports',
                            M.out_name(name).rsplit('.', 1)[0] + '-CHECK.txt')
        if os.path.isfile(path):
            data['check'][name] = check_counts(path)

    # 跨格式导出是次要产物：缺了不影响 latest.json（比如只构建了子集）
    exports = {}
    for name, e in man.get('exports', {}).items():
        path = os.path.join(M.ROOT, e['out'])
        if os.path.isfile(path):
            exports[name] = {'lines': count_lines(path),
                             'mb': round(os.path.getsize(path) / 1048576, 2),
                             'from': e['from']}
    if exports:
        data['exports'] = exports

    with open(os.path.join(M.ROOT, 'latest.json'), 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    print(json.dumps(data, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
