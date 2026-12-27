// ==UserScript==
// @name         FusionBlock 脚本 Lithium
// @name:zh-CN   FusionBlock 脚本 Lithium
// @namespace    https://fusionblock.gravlens.zh.kg/
// @version      2.6.0
// @description  拆反广告拦截遮罩、拦无手势弹窗与自动跳转、还原 AMP 页面、清掉 Cookie 横幅和固定广告条、补清残留广告位、隐藏信息流广告卡片并收拢空白广告位、提供简洁的网页阅读模式、抹掉跟踪参数。适配 AdGuard 内置脚本扩展、Via 浏览器、Tampermonkey、Violentmonkey 等加载器。
// @author       Gravlens
// @homepageURL  https://fusionblock.gravlens.zh.kg/
// @updateURL    https://fusionblock.gravlens.zh.kg/enhance.user.js
// @downloadURL  https://fusionblock.gravlens.zh.kg/enhance.user.js
// @match        *://*/*
// @include      http://*/*
// @include      https://*/*
// @run-at       document-start
// @grant        unsafeWindow
// @grant        GM_getValue
// @grant        GM_setValue
// @grant        GM_registerMenuCommand
// @noframes
// ==/UserScript==

/*
  参考的三个脚本：
  - Nvirya AdGuard 11.7.2（MIT）：反检测与遮罩处理的思路、
    恶意 meta refresh 的处理、原生函数伪装
  - AdGuard Popup Blocker 2.5：popunder 的判定，无手势即视为广告弹窗
  - AdGuard Disable AMP 1.0：AMP 地址形态收在这里的 AMP_PATHS 里
  没有整段搬运：那份 1.2 万行的主世界 hook 太重，会把正常站点一起改坏。
*/

(function () {
  'use strict';

  var W = window;
  try {
    if (typeof unsafeWindow !== 'undefined' && unsafeWindow) W = unsafeWindow;
    else if (W.wrappedJSObject) W = W.wrappedJSObject;
  } catch (e) { /* 保持 window */ }

  // @noframes 不是所有加载器都认，自己再挡一次顶层以外的 frame
  try {
    if (W.top && W.top !== W.self) return;
  } catch (e) { /* 跨域读不到 top 就按顶层处理 */ }

  var D = W.document;
  var HOST = W.location.hostname;

  /* ================= 配置 ================= */

  // 这些站完全不动
  var SKIP_HOSTS = [
    'github.com', 'gitee.com', 'githubusercontent.com', 'raw.githubusercontent.com',
    'baidu.com', 'zhihu.com',
    'weixin.qq.com', 'wechat.com', 'qq.com', 'alipay.com',
    'taobao.com', 'tmall.com', 'jd.com', 'unionpay.com',
    'gov.cn', '12306.cn', '95516.com', 'tenpay.com',
    'bankcomm.com', 'icbc.com.cn', 'ccb.com', 'abchina.com', 'boc.cn',
    'bankofchina.com', 'cmbchina.com', 'spdb.com.cn', 'cib.com.cn',
    'citicbank.com', 'cebbank.com', 'pingan.com'
  ];

  // 遮罩里出现这些词才当成反广告拦截提示
  var ADBLOCK_WORDS = [
    '广告拦截', '关闭拦截', '禁用广告', '关闭广告屏蔽', '屏蔽广告插件',
    'adblock', 'ad blocker', 'ad-blocker', 'adblocker',
    'whitelist this', 'disable your ad', 'turn off your ad'
  ];

  var COOKIE_SELECTORS = [
    '#cookie-banner', '#cookie-consent', '#onetrust-banner-sdk', '#cookie-notice',
    '.cookie-banner', '.cookie-notice', '.cookie-consent', '.cookie-bar', '.cookie-policy',
    '.cc-window', '.gdpr-banner', '.cmp-container', '.consent-banner',
    '[id*="cookie"][id*="banner"]', '[class*="cookie"][class*="banner"]'
  ];

  var STICKY_AD_SELECTORS = [
    '.sticky-ad', '.fixed-ad', '.bottom-ad', '.ad-sticky-bottom', '#bottom-ad',
    '.sticky-bottom-ad', '.bottom-fixed-ad'
  ];

  // 上游已经拦了网络请求，这里补清没被规则覆盖的广告容器和空白广告位。
  // 只认明确的广告类名/属性，不做 [class*="ad"] 这种宽匹配。
  var AD_SELECTOR = [
    '.adsbygoogle', 'ins.adsbygoogle',
    '[id^="google_ads"]', '[id^="div-gpt-ad"]', '[id*="google_ads_iframe"]',
    '[class*="adsbygoogle"]', '[class*="ad-slot"]', '[class*="ad_slot"]',
    '[class*="ad-container"]', '[class*="ad_container"]', '[class*="ad-banner"]',
    '[class*="ad_banner"]', '[class*="ad-wrapper"]', '[class*="ad_wrapper"]',
    '[class*="advert"]', '[class*="guanggao"]',
    '[id*="ad-slot"]', '[id*="ad_slot"]', '[id*="ad-container"]',
    '[id*="ad_container"]', '[id*="ad-banner"]', '[id*="ad_banner"]',
    '[data-ad-slot]', '[data-ad-client]', '[data-ad-unit]', '[data-ad]', '[data-advertisement]',
    '[data-sponsored]', '[class*="sponsored"]', '[id*="sponsored"]',
    '[class*="taboola"]', '[id*="taboola"]', '[class*="outbrain"]', '[id*="outbrain"]',
    '[class*="trc_rbox"]',
    '[aria-label="Advertisement"]', '[aria-label="广告"]',
    'iframe[src*="doubleclick.net"]', 'iframe[src*="googlesyndication.com"]',
    'iframe[src*="googleadservices.com"]', 'iframe[src*="amazon-adsystem.com"]',
    'iframe[src*="adnxs.com"]', 'iframe[src*="taboola.com"]', 'iframe[src*="outbrain.com"]',
    'iframe[src*="criteo."]', 'iframe[src*="pubmatic.com"]', 'iframe[src*="rubiconproject.com"]',
    'iframe[src*="openx.net"]', 'iframe[src*="adsrvr.org"]', 'iframe[src*="advertising.com"]'
  ].join(',');

  // 信息流卡片：先认“广告/赞助”这类小标签，再向上找卡片本身
  var FEED_CARD_SELECTOR = [
    'article', 'li', '[role="article"]',
    '[class*="feed"]', '[class*="card"]', '[class*="post"]', '[class*="note"]',
    '[class*="item"]', '[class*="stream"]', '[data-testid*="post"]', '[data-testid*="card"]'
  ].join(',');
  var FEED_LABEL_RE = /^(广告|赞助|推广|品牌推广|商业推广|赞助内容|广告内容|ad|ads|sponsored|promoted|advertisement)$/i;

  // 只清这类众所周知的投放/联盟参数，别的一概不动
  var TRACK_PARAMS = [
    'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
    'utm_id', 'utm_name', 'utm_reader', 'utm_referrer', 'utm_social', 'utm_brand',
    'gclid', 'gclsrc', 'dclid', 'wbraid', 'gbraid',
    'fbclid', 'msclkid', 'twclid', 'ttclid', 'yclid', 'igshid', 'li_fat_id',
    'mc_cid', 'mc_eid', '_hsenc', '_hsmi', 'vero_conv', 'vero_id', 'wickedid',
    'oly_anon_id', 'oly_enc_id', 'spm', 'scm', 'ref_src', 'ref_url'
  ];

  // AMP 地址的典型形态，取自 AdGuard Disable AMP 的 @include 清单
  var AMP_PATHS = /\/(amp|amp\/|amp-|articleAmp|ampNews|NewsViewAmp|articleViewAmp|amp_articleshow)\//i;

  /* ================= 工具 ================= */

  function isSkip(h) {
    h = String(h || '').toLowerCase();
    for (var i = 0; i < SKIP_HOSTS.length; i++) {
      var s = SKIP_HOSTS[i];
      if (h === s || h.slice(-(s.length + 1)) === '.' + s) return true;
    }
    return false;
  }

  // AdGuard / 油猴优先用 GM 存储；Via 和没有 GM API 的加载器退回 localStorage
  var STORE_PREFIX = 'fusionblock:';
  var hasGmStore = false;
  try {
    hasGmStore = typeof GM_getValue === 'function' && typeof GM_setValue === 'function';
  } catch (e) { /* 忽略 */ }

  function readValue(key) {
    if (hasGmStore) {
      try { return GM_getValue(key, null); } catch (e) { hasGmStore = false; }
    }
    try {
      var raw = W.localStorage.getItem(STORE_PREFIX + key);
      return raw === null ? null : raw;
    } catch (e) { return null; }
  }

  function writeValue(key, val) {
    if (hasGmStore) {
      try { GM_setValue(key, val); return; } catch (e) { hasGmStore = false; }
    }
    try { W.localStorage.setItem(STORE_PREFIX + key, String(val)); } catch (e) { /* 忽略 */ }
  }

  function store(key, val) {
    if (arguments.length === 1) return readValue(key);
    writeValue(key, val);
    return null;
  }

  function parseOffList(raw) {
    var list = raw || [];
    if (typeof list === 'string') {
      try { list = JSON.parse(list); } catch (e) { list = []; }
    }
    return Array.isArray(list) ? list : [];
  }

  function disabledHere() {
    if (/[?&]fboff=1/.test(W.location.search)) return true;
    return parseOffList(store('fb-off')).indexOf(HOST) !== -1;
  }

  function registerMenu(label, fn) {
    try {
      if (typeof GM_registerMenuCommand === 'function') {
        GM_registerMenuCommand(label, fn);
        return;
      }
    } catch (e) { /* 忽略 */ }
    try {
      if (typeof GM !== 'undefined' && GM && typeof GM.registerMenuCommand === 'function') {
        GM.registerMenuCommand(label, fn);
      }
    } catch (e) { /* 忽略 */ }
  }

  function disableHere() {
    var list = parseOffList(store('fb-off'));
    if (list.indexOf(HOST) === -1) list.push(HOST);
    store('fb-off', JSON.stringify(list));
    try { W.location.reload(); } catch (e) { /* 忽略 */ }
  }

  var seen = typeof WeakSet === 'function' ? new WeakSet() : null;
  function firstTime(el) {
    if (!seen) return true;
    if (seen.has(el)) return false;
    seen.add(el);
    return true;
  }

  function on(el, type, fn, cap) {
    try { el.addEventListener(type, fn, cap || false); } catch (e) { /* 忽略 */ }
  }

  /* ================= 1. 反广告拦截 ================= */

  // 只在页面真被锁住时才改，别碰正常布局
  function unlockScroll() {
    [D.documentElement, D.body].forEach(function (el) {
      if (!el) return;
      var cs = W.getComputedStyle(el);
      if (cs.overflow === 'hidden' || cs.overflowY === 'hidden') {
        el.style.setProperty('overflow', 'auto', 'important');
        el.style.setProperty('overflow-y', 'auto', 'important');
      }
      if (el === D.body && cs.position === 'fixed') {
        el.style.setProperty('position', 'static', 'important');
        el.style.removeProperty('padding-right');
        el.style.removeProperty('top');
      }
    });
  }

  // 页面上还压着一层浮层（灯箱、登录框、另一个弹窗）就别替它解锁。
  // 不看 role/aria：国内站点大量自定义 .modal，没有 ARIA。
  // 居中判定：水平距中线 < 12% 视口宽（合计中间 24% 带宽），
  // 垂直距中线 < 35% 视口高（1920×1080 下约 ±378px，够容纳偏上的登录框）。
  // 这样偏上 30% 的登录框算居中，顶部导航（cy≈0）和底部条（cy≈视口高）不算。
  function isCentered(r) {
    var cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2;
    return Math.abs(cx - W.innerWidth / 2) < W.innerWidth * 0.12 &&
           Math.abs(cy - W.innerHeight / 2) < W.innerHeight * 0.35;
  }

  function hasBlockingLayer() {
    var nodes;
    try { nodes = D.querySelectorAll('div,section,aside,dialog'); } catch (e) { return false; }
    var limit = Math.min(nodes.length, 2500);
    for (var i = 0; i < limit; i++) {
      var el = nodes[i];
      try {
        var cs = W.getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden') continue;
        if (cs.position !== 'fixed' && cs.position !== 'absolute') continue;
        var r = el.getBoundingClientRect();
        var area = r.width * r.height / (W.innerWidth * W.innerHeight);
        if (parseFloat(cs.opacity) < 0.05) continue;
        // 三层判据：大面积浮层；居中的小弹窗（登录框/灯箱多居中）；高位小浮层。
        // 只看面积会漏掉 300×200 的登录框（2.9% 视口）；只看居中会误伤
        // 顶部固定导航（水平居中、垂直靠上）和底部条，所以两者都要。
        // 贴边且不高的，是导航条/底部条，不是弹窗——它会一直存在，
        // 认成浮层就等于永不解锁滚动，比误解锁更糟。
        var bar = (r.top <= 2 || r.bottom >= W.innerHeight - 2) && r.height < W.innerHeight * 0.45;
        if (bar) continue;
        // 贴左边/右边的窄面板（侧边菜单）：不挡正文居中阅读，认成浮层会让页面永远锁着滚动。
        // 阈值取 min(26% 视口, 360px)：小屏按比例收，大屏封顶 360px。
        // 240~320px 的侧边菜单在 1366/1920/2560 上都排除；
        // 400px 以上的登录/购物车抽屉在三种屏宽上都算浮层，不因屏幕改判。
        var panelCap = Math.min(W.innerWidth * 0.26, 360);
        if (r.width < panelCap &&
            (r.left <= 2 || r.right >= W.innerWidth - 2)) continue;
        var z = parseInt(cs.zIndex, 10);
        if (area >= 0.2) return true;
        if (area < 0.015) continue;
        if (!isNaN(z) && z >= 1000) return true;
        if (isCentered(r)) return true;
      } catch (e) { /* 忽略 */ }
    }
    return false;
  }

  function looksLikeOverlay(el) {
    try {
      var cs = W.getComputedStyle(el);
      if (cs.visibility === 'hidden' || cs.display === 'none') return false;
      if (cs.position !== 'fixed' && cs.position !== 'absolute') return false;
      var area = el.getBoundingClientRect();
      var ratio = area.width * area.height / (W.innerWidth * W.innerHeight);
      // fixed 是浮层，25% 就够；absolute 常是正文布局，要几乎铺满且压在上层才算遮罩
      if (cs.position === 'fixed') return ratio > 0.25;
      // 已知漏判边界（有意为之，宁可留遮罩也不误删正文）：
      //   absolute 且面积 60% 以下的内联遮罩不处理；z-index 为 auto 的 60%~80% 层不处理。
      // absolute 多数是正文布局，所以面积和层级一起看：
      // ≥90% 视口 → 是遮罩（正文容器不会盖满整屏）；
      // 80%~90% 且 z-index≥10 → 是遮罩（Bootstrap 层就从这个量级开始）；
      // 60%~80% 需要 z-index≥1000 才认，否则可能只是大卡片。
      var z = parseInt(cs.zIndex, 10);
      if (ratio >= 0.9) return true;
      if (ratio > 0.8) return !isNaN(z) && z >= 10;
      return ratio > 0.6 && !isNaN(z) && z >= 1000;
    } catch (e) { return false; }
  }

  // 从命中的节点往上找，找到最大的那一层遮罩
  function killOverlay(el) {
    var node = el, hit = null;
    for (var i = 0; i < 5 && node && node !== D.body; i++) {
      if (looksLikeOverlay(node)) hit = node;
      node = node.parentElement;
    }
    if (hit) {
      hit.style.setProperty('display', 'none', 'important');
      return true;   // 解不解锁交给 pass()：旁边还有灯箱/登录框时不该解锁
    }
    return false;
  }

  function hasAdblockText(el) {
    var t = (el.textContent || '').toLowerCase();
    if (!t || t.length > 2000) return false;
    for (var i = 0; i < ADBLOCK_WORDS.length; i++) {
      if (t.indexOf(ADBLOCK_WORDS[i].toLowerCase()) !== -1) return true;
    }
    return false;
  }

  function sweepOverlays() {
    var nodes = D.querySelectorAll('div,section,aside,dialog');
    var limit = Math.min(nodes.length, 3000);
    for (var i = 0; i < limit; i++) {
      var el = nodes[i];
      if (!firstTime(el)) continue;
      if (!hasAdblockText(el)) continue;
      if (killOverlay(el)) return true;
    }
    return false;
  }

  /* ================= 2. 弹窗与自动跳转 ================= */

  var lastGesture = 0;
  ['pointerdown', 'mousedown', 'touchstart', 'keydown'].forEach(function (t) {
    on(D, t, function () { lastGesture = Date.now(); }, true);
  });

  function hasGesture() {
    try {
      if (W.navigator && W.navigator.userActivation) return W.navigator.userActivation.isActive;
    } catch (e) { /* 忽略 */ }
    return Date.now() - lastGesture < 1200;
  }

  // 拦截时给页面一个空壳窗口，比返回 null 安全
  function fakeWin() {
    var noop = function () {};
    return {
      closed: true, focus: noop, blur: noop, close: noop, postMessage: noop,
      location: { href: 'about:blank', replace: noop, assign: noop, reload: noop },
      document: { write: noop, writeln: noop, close: noop, open: noop }
    };
  }

  // 支付 / 登录 / OAuth 的弹窗，慢一点也是正经流程，不拦
  // 只认“整段相等”，不做子串匹配。广告 URL 里 pay/code/promo/secure 到处都是，
  // 子串匹配等于把白名单开成筛子（ads.example.com/click?code= 这种就漏过去了）。
  var FLOW_SEGS = {
    pay: 1, payment: 1, payments: 1, checkout: 1, cashier: 1, order: 1, orders: 1,
    trade: 1, oauth: 1, oauth2: 1, authorize: 1, authorization: 1, callback: 1,
    sso: 1, signin: 1, 'sign-in': 1, login: 1, logon: 1, auth: 1, '3ds': 1,
    verify: 1, verification: 1, passport: 1, redirect: 1, wallet: 1, transfer: 1
  };
  // 广告/追踪域名的特征词。命中它的域名，下面那些“像支付”的域名段一律不算数，
  // 否则 secure.adserver.com、pay.tracker.example.net 这种也会被放行。
  var AD_HOST_RE = /(^|\.)(ads?|adserver|adserv|adservice|track|tracker|tracking|promo|promotion|click|clicktrack|pop|popup|stats?|analytics|tag|banner|affiliate)\./i;
  // 域名的某一级整段等于这些词，才算银行/支付/网关；
  // secure-adserver.com、payday-loan-ads.com 这种整段不等，不算。
  var FLOW_LABELS = {
    bank: 1, ebank: 1, pay: 1, payment: 1, epay: 1, unionpay: 1, alipay: 1,
    tenpay: 1, wallet: 1, gateway: 1, secure: 1, acp: 1, cas: 1, sso: 1,
    auth: 1, passport: 1, oauth: 1, checkout: 1
  };
  var FLOW_HOSTS = [
    'accounts.google.com', 'appleid.apple.com', 'login.microsoftonline.com',
    'login.live.com', 'graph.qq.com', 'open.weibo.com', 'open.weixin.qq.com',
    'openauth.alipay.com', 'auth.alipay.com', 'passport.jd.com', 'passport.baidu.com'
  ];

  function isFlowUrl(u) {
    var i;
    for (i = 0; i < FLOW_HOSTS.length; i++) {
      if (u.hostname === FLOW_HOSTS[i] || u.hostname.slice(-FLOW_HOSTS[i].length - 1) === '.' + FLOW_HOSTS[i]) return true;
    }
    if (AD_HOST_RE.test(u.hostname)) return false;   // 广告域，免谈

    var labels = u.hostname.split('.');
    for (i = 0; i < labels.length; i++) if (FLOW_LABELS[labels[i]]) return true;

    var segs = u.pathname.toLowerCase().split('/');
    for (i = 0; i < segs.length; i++) if (FLOW_SEGS[segs[i]]) return true;
    return false;
  }

  // 无手势 + 跨域 = 广告弹窗；有手势的一律放行
  function guardOpen() {
    var nativeOpen = W.open;
    if (typeof nativeOpen !== 'function' || nativeOpen.__fb) return;
    var patched = function (url, name, features) {
      try {
        if (!hasGesture() && url) {
          var u = null;
          try { u = new W.URL(String(url), W.location.href); } catch (e) { u = null; }
          if (u && u.hostname && u.hostname !== HOST &&
              !isSkip(u.hostname) && !isFlowUrl(u)) {
            // 留一条线索：被拦的地址打到控制台，出问题时能直接看到
            try { console.debug('[FusionBlock] 拦下无手势弹窗: ' + u.href); } catch (e) { /* 忽略 */ }
            return fakeWin();
          }
        }
      } catch (e) { /* 忽略 */ }
      return nativeOpen.apply(this, arguments);
    };
    patched.__fb = true;
    try { patched.toString = function () { return 'function open() { [native code] }'; }; } catch (e) { /* 忽略 */ }
    try { W.open = patched; } catch (e) { /* 忽略 */ }
  }

  // 页面自己加的 meta refresh 跳转到外域，多半是广告
  function handleMeta(el, late) {
    if (!el || el.tagName !== 'META') return;
    if (!late) return;   // 初始 HTML 里的 meta refresh 可能是正经跳转（支付中转、老站点）
    if ((el.getAttribute('http-equiv') || '').toLowerCase() !== 'refresh') return;
    var m = (el.getAttribute('content') || '').match(/url\s*=\s*['"]?([^'";]+)/i);
    if (!m) return;
    try {
      var u = new W.URL(m[1].trim(), W.location.href);
      if (u.hostname === HOST || isSkip(u.hostname)) return;
      if (el.parentNode) el.parentNode.removeChild(el);
    } catch (e) { /* 忽略 */ }
  }

  /* ================= 3. AMP ================= */

  // google.com/amp/s/example.com/x -> example.com/x
  function deAmp(url) {
    if (!url) return url;
    var m = String(url).match(/^https?:\/\/(?:[a-z0-9-]+\.)*google\.[a-z.]+\/amp\/s\/(.+)$/i);
    if (m) return 'https://' + m[1];
    m = String(url).match(/^https?:\/\/(?:[a-z0-9-]+\.)*google\.[a-z.]+\/amp\/(?:[a-z]{2}\/)?(.+)$/i);
    if (m) return 'https://' + m[1];
    return url;
  }

  // 搜索结果页里直接改链接，点之前就绕开 AMP
  function rewriteLinks(root) {
    var as = (root || D).querySelectorAll('a[href*="/amp/"]');
    for (var i = 0; i < as.length; i++) {
      var a = as[i];
      var fixed = deAmp(a.getAttribute('href'));
      if (fixed !== a.getAttribute('href')) a.setAttribute('href', fixed);
    }
  }

  // 已经在 AMP 页上，就照 canonical 跳回原文
  function escapeAmp() {
    var path = W.location.pathname + W.location.search;
    var isAmp = AMP_PATHS.test(path) || /[?&]amp(=1|$)/i.test(W.location.search) ||
      D.documentElement.hasAttribute('amp') || D.documentElement.hasAttribute('\u26A1');
    if (!isAmp) return;
    var c = D.querySelector('link[rel="canonical"]');
    if (!c) return;
    var href = c.getAttribute('href');
    if (!href) return;
    try {
      var u = new W.URL(href, W.location.href);
      if (u.hostname === HOST && u.pathname === W.location.pathname) return;
      if (isSkip(u.hostname)) return;
      W.location.replace(u.href);
    } catch (e) { /* 忽略 */ }
  }

  /* ================= 4. 广告位补充清理 ================= */

  // 让 AdSense 的 push 变成空操作，脚本被拦截时页面不会一直重试拉广告
  function stubAdsByGoogle() {
    try {
      var cur = W.adsbygoogle;
      if (cur && typeof cur.push === 'function') {
        cur.push = function () { return 0; };
        return;
      }
      if (!cur) {
        var stub = [];
        stub.push = function () { return 0; };
        W.adsbygoogle = stub;
      }
    } catch (e) { /* 忽略 */ }
  }

  var adSeen = typeof WeakSet === 'function' ? new WeakSet() : null;
  var feedSeen = typeof WeakSet === 'function' ? new WeakSet() : null;
  var lastFeedScan = 0;

  function hasVisibleChild(node) {
    var kids = node.children || [];
    for (var i = 0; i < kids.length; i++) {
      var kid = kids[i];
      try {
        var cs = W.getComputedStyle(kid);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;
        var r = kid.getBoundingClientRect();
        if (r.width < 1 || r.height < 1) continue;
        if ((kid.textContent || '').trim()) return true;
        var tag = kid.tagName;
        if (tag === 'IMG' || tag === 'VIDEO' || tag === 'CANVAS' || tag === 'SVG' ||
            tag === 'BUTTON' || tag === 'INPUT' || tag === 'IFRAME') return true;
      } catch (e) { /* 忽略 */ }
    }
    var childNodes = node.childNodes || [];
    for (var j = 0; j < childNodes.length; j++) {
      if (childNodes[j].nodeType === 3 && (childNodes[j].nodeValue || '').trim()) return true;
    }
    return false;
  }

  // 广告位隐藏后，把空掉的包裹层一起收掉，别留一块白
  function collapseShell(el) {
    var node = el.parentElement;
    for (var i = 0; i < 4 && node && node !== D.body && node !== D.documentElement; i++) {
      var tag = node.tagName;
      if (tag === 'MAIN' || tag === 'ARTICLE' || tag === 'SECTION' || tag === 'NAV' ||
          tag === 'HEADER' || tag === 'FOOTER') break;
      if (hasVisibleChild(node)) break;
      try {
        var r = node.getBoundingClientRect();
        if (r.width > W.innerWidth * 0.98 && r.height > W.innerHeight * 0.5) break;
      } catch (e) { /* 忽略 */ }
      node.style.setProperty('display', 'none', 'important');
      node = node.parentElement;
    }
  }

  function hideAdSlots() {
    var nodes;
    try { nodes = D.querySelectorAll(AD_SELECTOR); } catch (e) { return 0; }
    var n = 0;
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el === D.body || el === D.documentElement) continue;
      if (adSeen) {
        if (adSeen.has(el)) continue;
        adSeen.add(el);
      } else {
        if (el.__fbAd) continue;
        el.__fbAd = 1;
      }
      try {
        var r = el.getBoundingClientRect();
        if (r.width * r.height > W.innerWidth * W.innerHeight * 0.6) continue;
      } catch (e) { /* 忽略 */ }
      el.style.setProperty('display', 'none', 'important');
      collapseShell(el);
      n++;
    }
    return n;
  }

  function findFeedCard(label) {
    var node = label.parentElement;
    var page = W.innerWidth * W.innerHeight;
    var lr = null;
    try { lr = label.getBoundingClientRect(); } catch (e) { /* 忽略 */ }
    for (var i = 0; i < 8 && node && node !== D.body && node !== D.documentElement; i++) {
      var tag = node.tagName;
      var hit = tag === 'ARTICLE' || tag === 'LI' ||
        (node.matches && node.matches(FEED_CARD_SELECTOR));
      if (hit) {
        try {
          var r = node.getBoundingClientRect();
          var area = r.width * r.height;
          // 卡片尺寸别太大；带 h1 的正文页不碰；广告标签通常在卡片顶部
          if (area > page * 0.01 && area < page * 0.55 &&
              !node.querySelector('h1') &&
              (!lr || lr.top - r.top < Math.min(120, r.height * 0.35))) {
            return node;
          }
        } catch (e) { /* 忽略 */ }
      }
      node = node.parentElement;
    }
    return null;
  }

  function hideFeedAds() {
    var nodes;
    try {
      nodes = D.querySelectorAll('span,em,i,b,strong,small,label,p,a,div[class*="tag"],div[class*="label"],div[class*="mark"],div[class*="badge"],div[class*="ad"]');
    } catch (e) { return 0; }
    var limit = Math.min(nodes.length, 4000);
    var n = 0;
    for (var i = 0; i < limit; i++) {
      var el = nodes[i];
      if (el.children && el.children.length) continue;
      var t = '';
      try { t = (el.textContent || '').replace(/\s+/g, ' ').trim(); } catch (e) { continue; }
      if (!t || t.length > 12 || !FEED_LABEL_RE.test(t)) continue;
      try { if (el.closest && el.closest('nav,footer')) continue; } catch (e) { /* 忽略 */ }
      var card = findFeedCard(el);
      if (!card) continue;
      if (feedSeen) {
        if (feedSeen.has(card)) continue;
        feedSeen.add(card);
      } else {
        if (card.__fbFeed) continue;
        card.__fbFeed = 1;
      }
      try {
        if ((card.textContent || '').trim().length > 4000) continue;
        // 带 abp:subscribe 的列表订阅卡不是信息流广告，别误伤
        if (card.querySelector && card.querySelector('a[href^="abp:"]')) continue;
      } catch (e) { /* 忽略 */ }
      card.style.setProperty('display', 'none', 'important');
      n++;
    }
    return n;
  }

  function maybeHideFeedAds() {
    var now = Date.now();
    if (now - lastFeedScan < 800) return;
    lastFeedScan = now;
    hideFeedAds();
  }

  function hideMatching(selectors) {
    var n = 0;
    selectors.forEach(function (sel) {
      var els;
      try { els = D.querySelectorAll(sel); } catch (e) { return; }
      for (var i = 0; i < els.length; i++) {
        els[i].style.setProperty('display', 'none', 'important');
        n++;
      }
    });
    return n;
  }

  /* ================= 5. 跟踪参数 ================= */

  // 只动 href 上的查询串，保留顺序和其它参数，不动路径和锚点
  function cleanHref(href) {
    var u;
    try { u = new W.URL(href, W.location.href); } catch (e) { return null; }
    if (u.protocol !== 'http:' && u.protocol !== 'https:') return null;
    if (isSkip(u.hostname)) return null;
    var raw = u.search;
    if (!raw || raw.length < 2) return null;

    var parts = raw.slice(1).split('&');
    var keep = [];
    var changed = false;
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      if (!p) continue;
      var k = p.split('=')[0];
      try { k = decodeURIComponent(k); } catch (e) { /* 原样比较 */ }
      if (TRACK_PARAMS.indexOf(k.toLowerCase()) !== -1) {
        changed = true;
        continue;
      }
      keep.push(p);
    }
    if (!changed) return null;
    return u.protocol + '//' + u.host + u.pathname +
      (keep.length ? '?' + keep.join('&') : '') + u.hash;
  }

  // 点击瞬间改 href，让浏览器用干净地址跳；不 preventDefault，站内路由照常
  function cleanLink(e) {
    var t = e.target;
    var a = t && t.closest ? t.closest('a[href]') : null;
    if (!a) return;
    var href = a.getAttribute('href');
    if (!href || href.charAt(0) === '#') return;
    var fixed = cleanHref(href);
    if (fixed) a.setAttribute('href', fixed);
  }

  // <a ping> 是点击上报，直接摘掉
  function dropPing(root) {
    var as;
    try { as = (root || D).querySelectorAll('a[ping]'); } catch (e) { return 0; }
    for (var i = 0; i < as.length; i++) as[i].removeAttribute('ping');
    return as.length;
  }


  /* ================= 6. 阅读模式 ================= */

  // 这些站的文章页默认进阅读模式；手动退出后会记住
  var READ_DEFAULT_HOSTS = [
    'zhihu.com', 'csdn.net', 'jianshu.com', 'juejin.cn', 'cnblogs.com',
    '51cto.com', 'segmentfault.com', 'oschina.net', 'infoq.cn', 'ithome.com',
    'mp.weixin.qq.com'
  ];

  var READ_CSS = [
    'html.fb-read-mode { --fb-read-bg: #fbfaf7; --fb-read-text: #24292f; --fb-read-link: #0969da; --fb-read-soft: #f0eee8; background: var(--fb-read-bg) !important; }',
    '@media (prefers-color-scheme: dark) { html.fb-read-mode { --fb-read-bg: #1e1e2e; --fb-read-text: #cdd6f4; --fb-read-link: #89b4fa; --fb-read-soft: #313244; } }',
    'html.fb-read-mode body { max-width: 780px !important; margin: 0 auto !important; padding: 18px 18px 78px !important; box-sizing: border-box !important; background: var(--fb-read-bg) !important; color: var(--fb-read-text) !important; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif !important; font-size: 17px !important; line-height: 1.85 !important; }',
    'html.fb-read-mode body * { color: var(--fb-read-text) !important; }',
    'html.fb-read-mode a, html.fb-read-mode a * { color: var(--fb-read-link) !important; }',
    'html.fb-read-mode pre, html.fb-read-mode code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace !important; }',
    'html.fb-read-mode pre { max-width: 100% !important; overflow-x: auto !important; padding: 12px !important; border-radius: 8px !important; background: var(--fb-read-soft) !important; }',
    'html.fb-read-mode code { background: var(--fb-read-soft) !important; border-radius: 4px !important; padding: 1px 4px !important; }',
    'html.fb-read-mode pre code { background: transparent !important; padding: 0 !important; }',
    'html.fb-read-mode img, html.fb-read-mode video, html.fb-read-mode iframe { max-width: 100% !important; height: auto !important; }',
    'html.fb-read-mode table { max-width: 100% !important; display: block !important; overflow-x: auto !important; }',
    'html.fb-read-mode #mainBox, html.fb-read-mode .blog-content-box, html.fb-read-mode .Question-mainColumn, html.fb-read-mode .QuestionAnswer-content, html.fb-read-mode .Post-Main, html.fb-read-mode .Post-RichTextContainer, html.fb-read-mode article, html.fb-read-mode main { width: auto !important; max-width: 100% !important; margin-left: auto !important; margin-right: auto !important; background: transparent !important; box-shadow: none !important; border: 0 !important; }',
    'html.fb-read-mode #article_content, html.fb-read-mode .blog-content-box { height: auto !important; max-height: none !important; overflow: visible !important; }',
    // 通用垃圾区
    'html.fb-read-mode body > header, html.fb-read-mode body > footer, html.fb-read-mode body > nav, html.fb-read-mode body > aside, html.fb-read-mode [role="banner"], html.fb-read-mode [role="navigation"], html.fb-read-mode [role="complementary"] { display: none !important; }',
    // 知乎
    'html.fb-read-mode .AppHeader, html.fb-read-mode .GlobalSideBar, html.fb-read-mode .Question-sideColumn, html.fb-read-mode .Post-Side, html.fb-read-mode .RecommendationList, html.fb-read-mode .TopstoryItem--advertCard, html.fb-read-mode .Pc-word, html.fb-read-mode .MobileAppPromotion, html.fb-read-mode .OpenAppButton, html.fb-read-mode .ContentItem-actions, html.fb-read-mode .RichContent-actions, html.fb-read-mode .Post-actions { display: none !important; }',
    // CSDN
    'html.fb-read-mode #csdn-toolbar, html.fb-read-mode .toolbar-inside, html.fb-read-mode .blog_container_aside, html.fb-read-mode .recommend-box, html.fb-read-mode .comment-box, html.fb-read-mode .csdn-side-toolbar, html.fb-read-mode .pulllog-box, html.fb-read-mode .hide-article-box, html.fb-read-mode .more-toolbox, html.fb-read-mode .template-box, html.fb-read-mode .blog-footer-bottom, html.fb-read-mode .blog-footer, html.fb-read-mode .passport-login-container, html.fb-read-mode .article-info-box { display: none !important; }',
    // 微信公众号文章
    'html.fb-read-mode .rich_media_area_extra, html.fb-read-mode .rich_media_tool, html.fb-read-mode #js_pc_qr_code, html.fb-read-mode .qr_code_pc, html.fb-read-mode .rich_media_meta_list { display: none !important; }',
    // 其他站点的常见侧栏 / 分享 / 推荐
    'html.fb-read-mode .sidebar, html.fb-read-mode .side-bar, html.fb-read-mode .share-toolbar, html.fb-read-mode .social-share, html.fb-read-mode .related-posts, html.fb-read-mode .recommend-list { display: none !important; }',
    '#fb-read-toggle { position: fixed !important; right: 14px !important; bottom: 18px !important; z-index: 2147483647 !important; width: 42px !important; height: 42px !important; padding: 0 !important; display: none; align-items: center; justify-content: center; border-radius: 50% !important; border: 1px solid rgba(128,128,128,.35) !important; background: rgba(30,30,46,.78) !important; color: #fff !important; font: 600 14px/1 -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif !important; box-shadow: 0 2px 10px rgba(0,0,0,.22) !important; opacity: .78; cursor: pointer; -webkit-tap-highlight-color: transparent; }',
    '#fb-read-toggle.on { background: #0969da !important; opacity: .92; }',
    '#fb-read-toggle:active { transform: scale(.94); }',
    'html.fb-read-mode #fb-read-toggle, html.fb-read-mode #fb-read-toggle * { color: #fff !important; }'
  ].join('\n');

  var readState = false;
  var readReady = false;
  var readButton = null;
  var lastReadSync = 0;

  function readPrefs() {
    var raw = store('read-mode');
    if (!raw) return { on: [], off: [] };
    try {
      if (typeof raw === 'string') raw = JSON.parse(raw);
      return {
        on: Array.isArray(raw.on) ? raw.on : [],
        off: Array.isArray(raw.off) ? raw.off : []
      };
    } catch (e) { return { on: [], off: [] }; }
  }

  function readHostIs(h, domain) {
    return h === domain || h.slice(-(domain.length + 1)) === '.' + domain;
  }

  function readDefaultHost() {
    var h = HOST.toLowerCase();
    for (var i = 0; i < READ_DEFAULT_HOSTS.length; i++) {
      if (readHostIs(h, READ_DEFAULT_HOSTS[i])) return true;
    }
    return false;
  }

  function readRemember(on) {
    var prefs = readPrefs();
    prefs.on = prefs.on.filter(function (x) { return x !== HOST; });
    prefs.off = prefs.off.filter(function (x) { return x !== HOST; });
    (on ? prefs.on : prefs.off).push(HOST);
    store('read-mode', JSON.stringify(prefs));
  }

  function injectReadCss() {
    if (D.getElementById('fb-read-css')) return true;
    var parent = D.head || D.documentElement;
    if (!parent) return false;
    var st = D.createElement('style');
    st.id = 'fb-read-css';
    st.textContent = READ_CSS;
    parent.appendChild(st);
    return true;
  }

  function readCandidate() {
    var h = HOST.toLowerCase();
    var selectors;
    if (readHostIs(h, 'zhihu.com')) {
      selectors = ['.Post-RichTextContainer', '.QuestionAnswer-content', '.Post-Main'];
    } else if (readHostIs(h, 'csdn.net')) {
      selectors = ['#content_views', '.blog-content-box'];
    } else if (h === 'mp.weixin.qq.com') {
      selectors = ['#js_content'];
    } else {
      selectors = [
        'article', '.post-content', '.article-content', '.entry-content',
        '.rich_media_content', '[role="main"]'
      ];
    }
    for (var i = 0; i < selectors.length; i++) {
      var nodes;
      try { nodes = D.querySelectorAll(selectors[i]); } catch (e) { continue; }
      for (var j = 0; j < nodes.length; j++) {
        try {
          var text = (nodes[j].textContent || '').trim();
          if (text.length >= 200) return nodes[j];
        } catch (e) { /* 忽略 */ }
      }
    }
    return null;
  }

  function updateReadButton(show) {
    if (!readButton) return;
    readButton.style.display = show ? 'flex' : 'none';
    readButton.textContent = readState ? '退' : '读';
    readButton.classList.toggle('on', readState);
    readButton.setAttribute('aria-label', readState ? '退出阅读模式' : '进入阅读模式');
    readButton.setAttribute('title', readState ? '退出阅读模式' : '进入阅读模式');
  }

  function ensureReadButton() {
    if (readButton || !D.body) return;
    var btn = D.createElement('button');
    btn.id = 'fb-read-toggle';
    btn.type = 'button';
    btn.textContent = '读';
    btn.setAttribute('aria-label', '进入阅读模式');
    btn.setAttribute('title', '进入阅读模式');
    btn.addEventListener('click', function (e) {
      try { e.preventDefault(); e.stopPropagation(); } catch (err) { /* 忽略 */ }
      setReadMode(!readState, true);
    }, true);
    D.body.appendChild(btn);
    readButton = btn;
  }

  function setReadMode(on, remember) {
    readState = !!on;
    try {
      D.documentElement.classList.toggle('fb-read-mode', readState);
    } catch (e) { /* 忽略 */ }
    updateReadButton(!!readCandidate());
    if (remember) readRemember(readState);
  }

  function syncReadMode() {
    if (!D.body) return;
    injectReadCss();
    ensureReadButton();
    var has = !!readCandidate();
    if (!has) {
      if (readState) setReadMode(false, false);
      updateReadButton(false);
      return;
    }
    if (!readReady) {
      readReady = true;
      var prefs = readPrefs();
      var want = prefs.on.indexOf(HOST) !== -1 ||
        (readDefaultHost() && prefs.off.indexOf(HOST) === -1);
      setReadMode(want, false);
      return;
    }
    updateReadButton(true);
  }

  function maybeSyncReadMode() {
    var now = Date.now();
    if (now - lastReadSync < 700) return;
    lastReadSync = now;
    syncReadMode();
  }

  function toggleReadMode() {
    if (!readState && !readCandidate()) return;
    setReadMode(!readState, true);
  }

  function initReadMode() {
    injectReadCss();
    if (D.body) {
      ensureReadButton();
      syncReadMode();
    } else {
      on(D, 'DOMContentLoaded', function () {
        ensureReadButton();
        syncReadMode();
      });
    }
    setTimeout(syncReadMode, 800);
    setTimeout(syncReadMode, 2200);
    setTimeout(syncReadMode, 4500);
    registerMenu('切换阅读模式', toggleReadMode);
  }

  /* ================= 启动 ================= */

  function boot() {
    if (disabledHere()) return;

    stubAdsByGoogle();
    guardOpen();
    rewriteLinks(D);
    dropPing(D);
    on(D, 'click', cleanLink, true);
    on(D, 'auxclick', cleanLink, true);
    on(D, 'contextmenu', cleanLink, true);

    var lastPass = 0;
    function pass() {
      var now = Date.now();
      if (now - lastPass < 600) return;
      lastPass = now;
      try {
        var a = sweepOverlays();
        hideMatching(COOKIE_SELECTORS);
        hideMatching(STICKY_AD_SELECTORS);
        hideAdSlots();
        maybeHideFeedAds();
        // 只在自己拆掉遮罩时解锁；Cookie 横幅旁边常常还有正常弹窗要锁滚动
        if (a && !hasBlockingLayer()) unlockScroll();
      } catch (e) { /* 忽略 */ }
    }

    pass();

    // AMP 页的 canonical 要等 head 解析完才在
    function ampLater() {
      try { escapeAmp(); } catch (e) { /* 忽略 */ }
    }
    if (D.readyState === 'loading') {
      on(D, 'DOMContentLoaded', ampLater);
    } else {
      ampLater();
    }
    setTimeout(ampLater, 900);

    // 有些站是延迟上遮罩的，补两次，不常驻
    setTimeout(pass, 1200);
    setTimeout(pass, 3200);

    // 页面后续插入的节点
    if (W.MutationObserver) {
      var obs = new W.MutationObserver(function (records) {
        for (var i = 0; i < records.length; i++) {
          var added = records[i].addedNodes;
          if (!added || !added.length) continue;
          for (var j = 0; j < added.length; j++) {
            var node = added[j];
            if (node.nodeType !== 1) continue;
            if (node.tagName === 'META') handleMeta(node, true);
            if (node.querySelectorAll) {
              var metas = node.querySelectorAll('meta[http-equiv]');
              for (var k = 0; k < metas.length; k++) handleMeta(metas[k], true);
            }
          }
        }
        rewriteLinks(D);
        dropPing(D);
        pass();
        maybeSyncReadMode();
      });
      function startObs() {
        try {
          if (!D.documentElement) return false;
          obs.observe(D.documentElement, { childList: true, subtree: true });
          setTimeout(function () { obs.disconnect(); }, 30000);
          return true;
        } catch (e) { return false; }
      }
      if (!startObs()) on(D, 'DOMContentLoaded', startObs);
    }


    initReadMode();
    registerMenu('在这儿出问题了？停用本扩展', disableHere);
  }

  try {
    boot();
  } catch (e) {
    // 任何异常都不该让页面卡住
  }
})();
