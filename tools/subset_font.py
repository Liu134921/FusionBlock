"""把霞鹜文楷裁成只含站点用字的 woff2。

改了文案、出现方框或变成系统字体时重跑：

    python3 tools/subset_font.py /path/to/LXGWWenKai-Regular.ttf /path/to/LXGWWenKai-Medium.ttf

字重源文件从 https://github.com/lxgw/LxgwWenKai/releases 下（Regular / Medium）。
没装 pyftsubset 时先 `pip install fonttools brotli`。
"""

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs/public/assets/fonts'
SOURCES = {  # 输入字重 -> 输出文件
    'Regular': 'lxgw-wenkai-regular.woff2',
    'Medium': 'lxgw-wenkai-medium.woff2',
}

# 额外补的符号：表格线、箭头、项目里会用到的排版字符
EXTRA = '　、。，．·—…‰「」『』“”‘’（）《》〈〉【】〔〕！？：；～×÷±°′″→←↑↓↔≈≠≤≥√∞㎡•–─│└├┌┐┘┬┴┼①②③④⑤⑥⑦⑧⑨⑩'


def collect_chars():
    chars = set(chr(c) for c in range(0x20, 0x7F))
    chars |= set(EXTRA)
    for path in (ROOT / 'docs').rglob('*'):
        if path.suffix not in {'.md', '.vue', '.ts', '.mts', '.js', '.json'}:
            continue
        parts = set(path.parts)
        if '.vitepress/cache' in '/'.join(path.parts) or 'dist' in parts:
            continue
        chars |= set(path.read_text(encoding='utf-8', errors='ignore'))
    return ''.join(sorted(c for c in chars if c.isprintable() or c == '\u3000'))


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 1
    tmp = pathlib.Path('/tmp/fusionblock-font-chars.txt')
    tmp.write_text(collect_chars(), encoding='utf-8')
    OUT.mkdir(parents=True, exist_ok=True)
    for src, weight in zip(argv[1:3], ['Regular', 'Medium']):
        dest = OUT / SOURCES[weight]
        subprocess.run([
            'pyftsubset', src,
            f'--text-file={tmp}',
            '--flavor=woff2',
            '--layout-features=*',
            '--no-hinting',
            '--desubroutinize',
            f'--output-file={dest}',
        ], check=True)
        print(f'{dest.relative_to(ROOT)}  {dest.stat().st_size // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
