"""语法校验器（fbcore syntax）的口径测试：没有二进制就跳过。"""
import subprocess
from pathlib import Path

import pytest

BIN = Path(__file__).resolve().parent.parent / 'core/target/release/fbcore'
pytestmark = pytest.mark.skipif(not BIN.exists(), reason='没有 fbcore 二进制')

GOOD = [
    '||a.com^',
    '||a.com^$third-party',
    '@@||a.com/x$script,domain=foo.com|~bar.com',
    '/^ads?\\d+\\./',
    'a.com##.banner',
    'a.com#@#.banner',
    'a.com#%#//scriptlet(\'abort-on-property-read\', \'x\')',
    'a.com#%#console.log(1)',
    'a.com$$script[tag-content="ads"]',
    'a.com#$#body{overflow:auto}',
    '||a.com^$csp=script-src \'self\'',
    '||a.com^$replace=/a,b/c/',
]

BAD = [
    'Some Title Line',                        # 图案里有空格
    'a.com##^script:has-text(x)',             # uBO 的 ##^
    'a.com#@#+js(aopr, x)',                   # uBO 的 +js 取消
    'a.com#$#abort-on-property-read x',        # 过程注入不是 CSS
    'a.com#%#//scriptlet(\'no-such-proc\')',  # 过程不存在（这行只报警告）
]


def run(lines):
    text = '\n'.join(lines) + '\n'
    p = subprocess.run([str(BIN), 'syntax', '/dev/stdin'], input=text,
                       capture_output=True, text=True)
    return p


def test_good_lines():
    p = run(GOOD)
    assert p.returncode == 0, p.stderr
    assert '语法错误 0' in p.stdout


def test_bad_lines():
    p = run(BAD)
    assert p.returncode == 1
    errs = [l for l in p.stderr.splitlines() if '[错误]' in l]
    assert len(errs) >= 3, p.stderr
