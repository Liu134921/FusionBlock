# -*- coding: utf-8 -*-
"""增强脚本的关键判定回归。

直接从 docs/public/enhance.user.js 里抽真实函数在 node 里跑，测试跟着源码走，
不会出现“测试和实现各写一份”的漂移。没装 node 就跳过。

覆盖范围（三条判定链）：
- 弹窗放行 test_popup_allowlist_tight_enough：
  放 —— ebank/gateway/pay 域名段、oauth/authorize 路径段、popo・storage・downloads
        这类只含子串的域名、ad-serving.com/pay（已知边界，故意锁定为放行）
  拦 —— ads/tracker/promo 域名、带 redirect_uri 或 client_id 的广告链、
        secure.adserver.com 这类“像支付”的广告域、banner.bbc.co.uk
- 遮罩识别 test_overlay_thresholds：
  fixed 25%、absolute 三档（≥90% / 80~90% && z≥10 / 60~80% && z≥1000）
- 解锁判定 test_blocking_layer_keeps_scroll_for_centered_modal：
  居中登录框（z 999 / 10000）、顶部导航、底部条、侧边菜单 320px、
  400px 抽屉在 1366/1920/2560 三种屏宽上的一致性
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'docs' / 'public' / 'enhance.user.js'

pytestmark = pytest.mark.skipif(shutil.which('node') is None, reason='需要 node')


def _slice(src, start, end):
    i = src.index(start)
    j = src.index(end, i)
    return src[i:j]


def _run(js):
    out = subprocess.run(['node', '-e', js], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def run_url_cases(cases):
    src = SRC.read_text(encoding='utf-8')
    parts = [
        _slice(src, 'var SKIP_HOSTS = [', '];') + '];',
        _slice(src, 'var FLOW_SEGS = {', 'var FLOW_HOSTS'),
        _slice(src, 'var FLOW_HOSTS = [', '];') + '];',
        _slice(src, 'function isFlowUrl', '// 无手势 + 跨域'),
    ]
    js = '\n'.join(parts) + """
    function isSkip(h){ h=String(h||'').toLowerCase();
      for (var i=0;i<SKIP_HOSTS.length;i++){var s=SKIP_HOSTS[i];
        if(h===s||h.slice(-(s.length+1))==='.'+s) return true;} return false; }
    var cases = %s;
    var out = cases.map(function(c){
      var u = new URL(c);
      return (!isSkip(u.hostname) && !isFlowUrl(u)) ? 'block' : 'pass';
    });
    process.stdout.write(JSON.stringify(out));
    """ % json.dumps(cases)
    return _run(js)


def run_overlay_cases(cases):
    src = SRC.read_text(encoding='utf-8')
    parts = [_slice(src, 'function looksLikeOverlay', '// 从命中的节点往上找')]
    js = """
    var W = {innerWidth: 1280, innerHeight: 800};
    W.getComputedStyle = function (el) { return el.__cs; };
    %s
    var cases = %s;
    var out = cases.map(function (c) {
      var rect = {width: 1280 * c.w, height: 800 * c.h,
                  left: 0, top: 0, right: 1280 * c.w, bottom: 800 * c.h};
      var el = {__cs: {position: c.pos, zIndex: c.z === null ? 'auto' : String(c.z),
                       display: 'block', visibility: 'visible'},
                getBoundingClientRect: function () { return rect; }};
      return looksLikeOverlay(el);
    });
    process.stdout.write(JSON.stringify(out));
    """ % ('\n'.join(parts), json.dumps(cases))
    return _run(js)


def run_blocking_cases(cases):
    """cases 每项：pos/w/h/x/y/z，可选 vw/vh（默认 1280x800）。"""
    src = SRC.read_text(encoding='utf-8')
    parts = [
        _slice(src, 'function isCentered', 'function hasBlockingLayer'),
        _slice(src, 'function hasBlockingLayer', 'function looksLikeOverlay'),
    ]
    js = """
    var cases = %s;
    var W = {innerWidth: cases[0].vw || 1280, innerHeight: cases[0].vh || 800};
    W.getComputedStyle = function (el) { return el.__cs; };
    %s
    var nodes = cases.map(function (c) {
      var w = W.innerWidth * c.w, h = W.innerHeight * c.h;
      var left = W.innerWidth * c.x, top = W.innerHeight * c.y;
      return {__cs: {position: c.pos, zIndex: c.z === null ? 'auto' : String(c.z),
                     display: 'block', visibility: 'visible', opacity: '1'},
              getBoundingClientRect: function () {
                return {width: w, height: h, left: left, top: top,
                        right: left + w, bottom: top + h}; }};
    });
    var D = {querySelectorAll: function () { return nodes; }};
    process.stdout.write(JSON.stringify(hasBlockingLayer()));
    """ % (json.dumps(cases), '\n'.join(parts))
    return _run(js)


def test_popup_allowlist_tight_enough():
    cases = [
        # 该放：支付/银行/网关/OAuth
        'https://ebank.example.cn/entry?token=abc',
        'https://gateway.example.com/redirect?x=1',
        'https://pay.example.org/step2',
        'https://example.com/oauth/authorize?redirect_uri=https%3A%2F%2Fa.cn',
        # 该放：域名里含 pop/tag/ads 字样但整段不等（popo、storage、downloads）
        'https://popo.oppomobile.com/oauth/authorize?x=1',
        'https://storage.bankofamerica.com/pay',
        'https://downloads.example.com/checkout',
        # 已知边界：连字符广告域 + 支付路径，目前放行，改词表时要能看到它变了
        'https://ad-serving.com/pay',
        # 该拦：带 OAuth 参数但目标是广告/追踪站的
        'https://ads.example.com/click?redirect_uri=https://promo.example.net/',
        'https://tracker.example.com/go?client_id=ad123&state=x',
        # 该拦：域名段像支付、但整体是广告域
        'https://secure.adserver.com/click',
        'https://pay.tracker.example.net/promo',
        'https://gateway.ads.example.org/go',
        # 该拦：广告落地页，哪怕带 pay/code/secure 字样
        'https://ads.example.net/promo',
        'https://ad.xxx-tracking.com/click?id=9',
        'https://ads.example.com/click?code=abc',
        'https://promo.example.com/entry?token=xyz',
        'https://payday-loan-ads.com/promo',
        'https://secure-adserver.com/click',
        # 该拦：带 banner 段的主机，即使路径像入口
        'https://banner.bbc.co.uk/entry',
    ]
    got = run_url_cases(cases)
    want = ['pass'] * 8 + ['block'] * 12
    assert got == want, dict(zip(cases, got))


def test_overlay_thresholds():
    cases = [
        {'pos': 'fixed', 'w': 1.0, 'h': 1.0, 'z': 1},     # True
        {'pos': 'fixed', 'w': 1.0, 'h': 0.3, 'z': None},  # True
        {'pos': 'fixed', 'w': 1.0, 'h': 0.1, 'z': None},  # False
        {'pos': 'absolute', 'w': 1.0, 'h': 1.0, 'z': 1},  # True（铺满不要求层级）
        {'pos': 'absolute', 'w': 1.0, 'h': 0.85, 'z': 100},   # True
        {'pos': 'absolute', 'w': 1.0, 'h': 0.7, 'z': 100},    # False
        {'pos': 'absolute', 'w': 1.0, 'h': 0.7, 'z': 1000},   # True
    ]
    assert run_overlay_cases(cases) == [True, True, False, True, True, False, True]


def test_blocking_layer_keeps_scroll_for_centered_modal():
    # 300×200 居中登录框，z-index 只有 999：仍然算浮层
    small_modal = {'pos': 'fixed', 'w': 300 / 1280, 'h': 200 / 800,
                   'x': (1280 - 300) / 2 / 1280, 'y': (800 - 200) / 2 / 800, 'z': 999}
    assert run_blocking_cases([small_modal]) is True
    # 顶部固定导航条：不算浮层，否则永远不解锁滚动
    top_nav = {'pos': 'fixed', 'w': 1.0, 'h': 72 / 800, 'x': 0, 'y': 0, 'z': 999}
    assert run_blocking_cases([top_nav]) is False
    # 跨视口一致性：400px 抽屉在 1366 / 1920 / 2560 上都算浮层，320px 菜单都不算
    for vw in (1366, 1920, 2560):
        base = {'pos': 'fixed', 'h': 1.0, 'y': 0, 'z': 9999, 'vw': vw, 'vh': 800}
        drawer = dict(base, w=400 / vw, x=(vw - 400) / vw)
        menu = dict(base, w=320 / vw, x=0)
        assert run_blocking_cases([drawer]) is True, vw
        assert run_blocking_cases([menu]) is False, vw

    # 侧边菜单 200px（15.6% 宽）：贴边窄面板，不算浮层（否则永不解锁滚动）
    assert run_blocking_cases([{'pos': 'fixed', 'w': 200 / 1280, 'h': 1.0,
                                'x': 0, 'y': 0, 'z': 9999}]) is False
    # 登录抽屉 500px（39% 宽 @1280）：算浮层，不能误解锁
    assert run_blocking_cases([{'pos': 'fixed', 'w': 500 / 1280, 'h': 1.0,
                                'x': (1280 - 500) / 1280, 'y': 0, 'z': 9999}]) is True
    # 高 z-index 的顶部固定条：命中 z>=1000 也不算浮层
    assert run_blocking_cases([{'pos': 'fixed', 'w': 1.0, 'h': 72 / 800,
                                'x': 0, 'y': 0, 'z': 9999}]) is False
    # 底部固定条：同样不算
    bottom_bar = {'pos': 'fixed', 'w': 1.0, 'h': 60 / 800, 'x': 0,
                  'y': (800 - 60) / 800, 'z': 999}
    assert run_blocking_cases([bottom_bar]) is False


def run_feed_hide(has_subscribe):
    src = SRC.read_text(encoding='utf-8')
    parts = [
        _slice(src, '  var FEED_CARD_SELECTOR = [', '  var FEED_LABEL_RE ='),
        _slice(src, '  var FEED_LABEL_RE =', '  // 只清'),
        _slice(src, '  function findFeedCard', '  function maybeHideFeedAds'),
    ]
    js = """
    var W = {innerWidth: 1280, innerHeight: 800};
    var D = {};
    var feedSeen = typeof WeakSet === 'function' ? new WeakSet() : null;
    var hasSubscribe = %s;
    var hidden = false;
    var subscribe = hasSubscribe ? {} : null;
    var body = {tagName: 'BODY'};
    var card = {
      tagName: 'ARTICLE',
      parentElement: body,
      textContent: '广告 条目 一键添加至 AdGuard',
      style: {setProperty: function (k, v) { if (k === 'display' && v === 'none') hidden = true; }},
      matches: function () { return true; },
      querySelector: function (sel) {
        if (sel === 'h1') return null;
        if (sel === 'a[href^="abp:"]') return subscribe;
        return null;
      },
      getBoundingClientRect: function () { return {width: 600, height: 140, top: 10}; }
    };
    var header = {
      tagName: 'HEADER', parentElement: card, matches: function () { return false; },
      getBoundingClientRect: function () { return {width: 600, height: 30, top: 10}; }
    };
    var label = {
      tagName: 'SPAN', parentElement: header, children: [], textContent: '广告',
      closest: function () { return null; },
      getBoundingClientRect: function () { return {top: 14, width: 20, height: 16}; }
    };
    D.querySelectorAll = function () { return [label]; };
    %s
    hideFeedAds();
    process.stdout.write(JSON.stringify(hidden));
    """ % ('true' if has_subscribe else 'false', '\n'.join(parts))
    return _run(js)


def test_feed_hide_skips_subscription_card():
    assert run_feed_hide(True) is False
    assert run_feed_hide(False) is True


def test_clean_mode_default_hosts():
    src = SRC.read_text(encoding='utf-8')
    parts = [
        _slice(src, '  var CLEAN_DEFAULT_HOSTS = [', '  var CLEAN_CSS =') + '  var CLEAN_CSS = "";',
        _slice(src, '  function cleanHostIs', '  function cleanRemember'),
    ]
    js = """
    var HOST = '';
    %s
    var cases = %s;
    process.stdout.write(JSON.stringify(cases.map(function (h) {
      HOST = h; return cleanDefaultHost();
    })));
    """ % ('\n'.join(parts), json.dumps([
        'www.zhihu.com', 'zhuanlan.zhihu.com', 'blog.csdn.net', 'example.com',
        'notzhihu.com', 'mp.weixin.qq.com',
    ]))
    assert _run(js) == [True, True, True, False, False, True]
    assert 'background: var(--fb-read-bg)' not in src
    assert 'body { max-width: 780px' not in src


def run_ad_slot_cases(cases):
    src = SRC.read_text(encoding='utf-8')
    parts = [_slice(src, '  var AD_WORD_RE =', '  // 信息流卡片')]
    js = """
    %s
    var cases = %s;
    var nodes = cases.map(function (c) {
      var attrs = c.attrs || {};
      return {
        tagName: c.tag || 'DIV',
        className: c.cls || '',
        id: c.id || '',
        hasAttribute: function (k) { return Object.prototype.hasOwnProperty.call(attrs, k); },
        getAttribute: function (k) {
          if (k === 'class') return this.className;
          if (k === 'id') return this.id;
          return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null;
        }
      };
    });
    process.stdout.write(JSON.stringify(nodes.map(isAdSlot)));
    """ % ('\n'.join(parts), json.dumps(cases))
    return _run(js)


def test_ad_slot_does_not_match_substrings_in_normal_classes():
    cases = [
        {'tag': 'DIV', 'cls': 'head-banner'},
        {'tag': 'DIV', 'cls': 'head-container'},
        {'tag': 'DIV', 'cls': 'download-slot'},
        {'tag': 'DIV', 'cls': 'thread-banner'},
        {'tag': 'DIV', 'cls': 'thread-card'},
        {'tag': 'DIV', 'cls': 'ad-banner'},
        {'tag': 'DIV', 'cls': 'top-ad-wrapper'},
        {'tag': 'DIV', 'cls': 'sponsored-card'},
        {'tag': 'DIV', 'cls': 'adsbygoogle'},
        {'tag': 'INS', 'cls': 'adsbygoogle'},
        {'tag': 'DIV', 'id': 'div-gpt-ad-123'},
        {'tag': 'DIV', 'cls': 'card', 'attrs': {'aria-label': '广告'}},
        {'tag': 'DIV', 'attrs': {'data-ad': 'false'}},
        {'tag': 'DIV', 'attrs': {'data-ad': 'true'}},
        {'tag': 'DIV', 'attrs': {'data-sponsored': '0'}},
        {'tag': 'IFRAME', 'attrs': {'src': 'https://googleads.g.doubleclick.net/x'}},
        {'tag': 'IFRAME', 'attrs': {'src': 'https://example.com/embed'}},
    ]
    assert run_ad_slot_cases(cases) == [
        False, False, False, False, False,
        True, True, True, True, True, True, True,
        False, True, False, True, False,
    ]


def test_clean_mode_keeps_functional_areas_and_scopes_host_rules():
    src = SRC.read_text(encoding='utf-8')
    css = _slice(src, '  var CLEAN_CSS = [', '  ].join')
    for s in ('.ContentItem-actions', '.RichContent-actions', '.Post-actions',
              '.rich_media_tool', '.comment-box', '.more-toolbox', '.toolbar-inside',
              'html.fb-clean-mode .sidebar'):
        assert s not in css, s
    for s in ('html.fb-clean-mode.fb-clean-zhihu', 'html.fb-clean-mode.fb-clean-csdn',
              'html.fb-clean-mode.fb-clean-weixin', 'data-fb-clean-noise'):
        assert s in css, s


def run_eco_cases(cases):
    src = SRC.read_text(encoding='utf-8')
    parts = [
        _slice(src, 'var ECO_SUFFIXES = [', 'function isEcoHost'),
        _slice(src, 'function isEcoHost', 'function parseEcoUrl'),
    ]
    js = """
    %s
    var cases = %s;
    var out = cases.map(function (c) { return isEcoAdUrl(new URL(c)); });
    process.stdout.write(JSON.stringify(out));
    """ % ('\n'.join(parts), json.dumps(cases))
    return _run(js)


def test_eco_ad_url_matching():
    cases = [
        'https://p3-ad-sign.byteimg.com/x',
        'https://api.bilibili.com/x/ad/list',
        'https://hdslb.com/bfs/ad/foo.jpg',
        'https://data.bilibili.com/v2/log/web',
        'https://www.douyin.com/aweme/v1/web/solution/resource/list/abc_banner&x=1',
        'https://log0-normal-lq.toutiaoapi.com/x',
        'https://api.bilibili.com/x/web-interface/view',
        'https://www.bilibili.com/video/BV1',
        'https://hdslb.com/bfs/face/avatar.jpg',
        'https://upos-sz-mirrorcos.bilivideo.com/x',
        'https://www.douyin.com/aweme/v1/web/feed',
        'https://s.search.bilibili.com/x',
        'https://partner.toutiao.com/api',
        'https://example.com/ad/x',
    ]
    assert run_eco_cases(cases) == [
        True, True, True, True, True, True,
        False, False, False, False, False, False, False, False,
    ]
