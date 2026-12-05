# -*- coding: utf-8 -*-
"""规则行格式识别的唯一实现。

optimize.py（生成产物）和 check_domains.py（体检）必须用同一套判别正则，
否则两边对"这条规则拦了什么"的理解会漂——历史上 exset 恒为空集的 bug 就是这么来的。

四类形态：
  hosts     0.0.0.0 a.com / 127.0.0.1 a.com # 注释 / ::1 a.com
  纯域名    ||a.com^  （含可选 $修饰符）—— 拦 a.com 及所有子域
  路径类    ||a.com/path...  |https://a.com/x   —— 只拦这一个 URL/路径
  例外      @@ 前缀
"""
import re

# 行尾注释（ad-wars 风格 `127.0.0.1 a.com #-> 注释`）由调用方先截断再匹配
HOSTS_RE = re.compile(r'^(?:0\.0\.0\.0|127\.0\.0\.1|::1)\s+(\S+)\s*$')
# 纯域名（已小写、去尾点）：至少一个点，标签字符合法，无路径/通配/修饰符
BARE_DOMAIN_RE = re.compile(r'^(?:[a-z0-9](?:[a-z0-9_-]*[a-z0-9])?\.)+[a-z]{2,}$')
DOM_RE = re.compile(r'^\|\|([^\^/$|]+)\^(\$[^\s]*)?$')
DOM_PATH_RE = re.compile(r'^\|\|([^\^/$|]+)([/^].*)$')
URL_RE = re.compile(r'^[|]?https?://([^/^]+)')
COS_RE = re.compile(r'##|#@#|#\$#|#%#|#\?#')


def norm_host(s):
    """域名统一成小写、去尾点的形式。"""
    return s.lower().rstrip('.')


def is_bare_domain(s):
    return bool(BARE_DOMAIN_RE.match(s))
