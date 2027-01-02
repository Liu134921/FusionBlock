// ==UserScript==
// @name         FusionBlock 脚本 Lithium
// @name:zh-CN   FusionBlock 脚本 Lithium
// @namespace    https://fusionblock.gravlens.zh.kg/
// @version      2.7.0
// @description  拆反广告拦截遮罩、拦无手势弹窗与自动跳转、还原 AMP 页面、清掉 Cookie 横幅和固定广告条、补清残留广告位、隐藏信息流广告卡片并收拢空白广告位、提供精简网页干扰元素的界面优化、抹掉跟踪参数；字节/B站广告请求被拦时补空响应。适配 AdGuard 内置脚本扩展、Via 浏览器、Tampermonkey、Violentmonkey 等加载器。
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
  // 这里只负责缩小候选范围，真正隐藏前还会按类名/ID 的完整词检查一遍，
  // 避免 head-banner 命中 ad-banner、download-slot 命中 ad-slot 这类误杀。
  var AD_CANDIDATE_SELECTOR = [
    '.adsbygoogle', 'ins.adsbygoogle',
    '[id^="google_ads"]', '[id^="div-gpt-ad"]', '[id*="google_ads_iframe"]',
    '[class*="adsbygoogle"]',
    '[class~="ad"]', '[class~="ads"]', '[class~="sponsored"]', '[class~="promoted"]',
    '[class*="sponsored"]', '[class*="promoted"]', '[id*="sponsored"]', '[id*="promoted"]',
    '[class*="ad-"]', '[class*="ad_"]', '[class*="-ad"]', '[class*="_ad"]',
    '[class*="advert"]', '[class*="guanggao"]',
    '[class*="adslot"]', '[class*="adbox"]', '[class*="adbanner"]',
    '[class*="adcontainer"]', '[class*="adwrapper"]', '[class*="adunit"]',
    '[id*="ad-"]', '[id*="ad_"]', '[id*="-ad"]', '[id*="_ad"]',
    '[id*="advert"]', '[id*="guanggao"]',
    '[class*="taboola"]', '[id*="taboola"]', '[class*="outbrain"]', '[id*="outbrain"]',
    '[class*="trc_rbox"]',
    '[aria-label="Advertisement"]', '[aria-label="广告"]',
    '[data-ad-slot]', '[data-ad-client]', '[data-ad-unit]', '[data-ad]', '[data-advertisement]',
    '[data-sponsored]',
    'iframe[src*="doubleclick.net"]', 'iframe[src*="googlesyndication.com"]',
    'iframe[src*="googleadservices.com"]', 'iframe[src*="amazon-adsystem.com"]',
    'iframe[src*="adnxs.com"]', 'iframe[src*="taboola.com"]', 'iframe[src*="outbrain.com"]',
    'iframe[src*="criteo."]', 'iframe[src*="pubmatic.com"]', 'iframe[src*="rubiconproject.com"]',
    'iframe[src*="openx.net"]', 'iframe[src*="adsrvr.org"]', 'iframe[src*="advertising.com"]'
  ].join(',');

  var AD_WORD_RE = /^(ad|ads|advert|adverts|advertisement|advertising|adslot|adbox|adbanner|adcontainer|adwrapper|adunit|adsbygoogle|sponsor|sponsored|promoted|guanggao)$/;
  var AD_IFRAME_RE = /doubleclick\.net|googlesyndication\.com|googleadservices\.com|amazon-adsystem\.com|adnxs\.com|taboola\.com|outbrain\.com|criteo\.|pubmatic\.com|rubiconproject\.com|openx\.net|adsrvr\.org|advertising\.com/i;

  function hasAdWord(value) {
    var v = String(value || '').toLowerCase();
    if (!v) return false;
    if (/(taboola|outbrain|trc_rbox)/.test(v)) return true;
    var tokens = v.split(/\s+/);
    for (var i = 0; i < tokens.length; i++) {
      var parts = tokens[i].split(/[-_]+/);
      for (var j = 0; j < parts.length; j++) {
        if (AD_WORD_RE.test(parts[j])) return true;
      }
    }
    return false;
  }

  function attrIsOn(el, name) {
    if (!el.hasAttribute || !el.hasAttribute(name)) return false;
    var v = String(el.getAttribute(name) || '').trim().toLowerCase();
    return v !== 'false' && v !== '0' && v !== 'no' && v !== 'off' && v !== 'none';
  }

  function isAdSlot(el) {
    var cls = el.className;
    if (typeof cls !== 'string') cls = el.getAttribute ? el.getAttribute('class') : '';
    if (hasAdWord(cls) || hasAdWord(el.id)) return true;
    var aria = el.getAttribute ? el.getAttribute('aria-label') : '';
    if (aria && /^(advertisement|advertising|广告|赞助|sponsored)$/i.test(String(aria).trim())) return true;
    if (el.tagName === 'IFRAME') {
      var src = el.getAttribute ? (el.getAttribute('src') || '') : '';
      if (AD_IFRAME_RE.test(src)) return true;
    }
    var flags = ['data-ad-slot', 'data-ad-client', 'data-ad-unit', 'data-advertisement', 'data-ad', 'data-sponsored'];
    for (var i = 0; i < flags.length; i++) {
      if (attrIsOn(el, flags[i])) return true;
    }
    return false;
  }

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


  /* ================= 0. 字节系 / B 站系空资源兜底 ================= */

  // 与规则层保持一致：这些域名的广告请求被拦时，脚本返回空响应，别让页面报错卡死
  var ECO_SUFFIXES = [
    'bytedance.com', 'bytedance.net', 'bytedance.org', 'bytedance.im',
    'bytedns.net', 'bytednsdoc.com',
    'byteimg.com', 'bytecdn.cn', 'bytegoofy.com', 'bytescm.com', 'byteicdn.com',
    'byteoversea.com', 'bytetos.com', 'ibytedtos.com', 'ibytecdn.cn', 'ibytecdn.com',
    'pstatp.com', 'ipstatp.com', 'snssdk.com', 'isnssdk.com', 'sgsnssdk.com',
    'toutiao.com', 'toutiaostatic.com', 'toutiaoimg.com', 'toutiaoapi.com', 'toutiaoyule.com',
    'douyin.com', 'douyincdn.com', 'douyinstatic.com', 'douyinvod.com', 'douyinpic.com',
    'ixigua.com', 'ixiguavideo.com', 'zjcdn.com', 'fqnovel.com',
    'amemv.com', 'zijieapi.com',
    'pglstatp-toutiao.com', 'pangolin-sdk-toutiao.com', 'pangle.io',
    'pangolin-sdk-toutiao1.com', 'pangolin-sdk-toutiao2.com',
    'pangolin-sdk-toutiao3.com', 'pangolin-sdk-toutiao4.com',
    'pangolin-sdk-toutiao5.com', 'pangolin-sdk-toutiao-b.com',
    'tiktokpangle.us', 'tiktokpangle-cdn-us.com',
    'bilibili.com', 'bilibili.cn', 'bilivideo.com', 'bilivideo.cn',
    'hdslb.com', 'biliapi.com', 'biliapi.net', 'biliimg.com',
    'biliapp.com', 'biliapp.net', 'bilicdn.com', 'biligame.com', 'b23.tv'
  ];
  var ECO_AD_HOST_RE = /(^|[.-])(ad|ads|advert|adverts|advertisement|advertising|adserver|adservice|analytics|log|logs|mon|monitor|mssdk|pangolin|pangle|tiktokpangle|tracker|track|impression|dataflow|stat|stats|collect|pixel|beacon|report|abtest|frontier|sdfp|dm|data|interface|miniapp|pcdn|polaris|tnc|applog|rtlog|mcs|gecko|ipstatp)[0-9]*([.-]|$)/i;
  var ECO_AD_PATH_RE = /(\/ad\/|\/ads\/|\/advert|\/banner|\/bannersdk|\/web_ads\/|\/pixel|\/log\/|\/action_log|\/user_log|\/at\/log|\/monitor|\/analytics|\/collect|\/impression|\/tracker|\/fingerprint|\/bili-collect|\/cm-sdk\/|\/bfs\/ad\/|\/html\/ads-index|\/x\/ad\/|\/res\/locs|\/getpcbanner|\/recommend\?aid=|\/reads-sdk|\/partner_recommend|\/picment\.|\/bfd\.js|\/push\.js|\/raven\.js|\/ttstatistics\.|\/captcha\/report|\/special\/recommend|\/user-fingerprint|ads-index|_banner|bonus_)/i;
  // 1 秒空白视频，给不认 $redirect 的加载器兜底
  var BLANK_GIF = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==';
  var BLANK_MP4 = 'data:video/mp4;base64,' + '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';

  function isEcoHost(h) {
    h = String(h || '').toLowerCase();
    for (var i = 0; i < ECO_SUFFIXES.length; i++) {
      var s = ECO_SUFFIXES[i];
      if (h === s || h.slice(-(s.length + 1)) === '.' + s) return true;
    }
    return false;
  }

  function isEcoAdUrl(u) {
    if (!u || !u.hostname || !isEcoHost(u.hostname)) return false;
    if (ECO_AD_HOST_RE.test(u.hostname)) return true;
    return ECO_AD_PATH_RE.test(String(u.pathname || '') + String(u.search || ''));
  }

  function parseEcoUrl(url) {
    try { return new W.URL(String(url), W.location.href); } catch (e) { return null; }
  }

  function emptyBody(xhr, u) {
    var text = '{}';
    var resp = text;
    try {
      if (xhr.responseType === 'json') resp = {};
      else if (xhr.responseType === 'blob' && W.Blob) {
        try { resp = new W.Blob([text], {type: 'application/json'}); } catch (e) { resp = text; }
      } else if (xhr.responseType === 'arraybuffer' && W.TextEncoder) {
        try { resp = new W.TextEncoder().encode(text).buffer; } catch (e) { resp = text; }
      }
      Object.defineProperty(xhr, 'readyState', {value: 4, configurable: true});
      Object.defineProperty(xhr, 'status', {value: 200, configurable: true});
      Object.defineProperty(xhr, 'statusText', {value: 'OK', configurable: true});
    } catch (e) { return false; }
    try { Object.defineProperty(xhr, 'responseText', {value: text, configurable: true}); } catch (e) { /* 忽略 */ }
    try { Object.defineProperty(xhr, 'response', {value: resp, configurable: true}); } catch (e) { /* 忽略 */ }
    try { Object.defineProperty(xhr, 'responseURL', {value: u ? u.href : '', configurable: true}); } catch (e) { /* 忽略 */ }
    return true;
  }

  function fireXhr(xhr, type) {
    try {
      xhr.dispatchEvent(new W.Event(type));
      return;
    } catch (e) { /* 退回直接调用回调 */ }
    var h = xhr['on' + type];
    if (typeof h === 'function') {
      try { h.call(xhr, {type: type, target: xhr}); } catch (e) { /* 忽略 */ }
    }
  }

  function patchXhr() {
    var XP = W.XMLHttpRequest && W.XMLHttpRequest.prototype;
    if (!XP || XP.__fb) return;
    var nativeOpen = XP.open;
    var nativeSend = XP.send;
    if (typeof nativeOpen !== 'function' || typeof nativeSend !== 'function') return;
    var opened = function (method, url) {
      try { this.__fbUrl = String(url); } catch (e) { /* 忽略 */ }
      return nativeOpen.apply(this, arguments);
    };
    var sent = function () {
      var xhr = this;
      var u = null;
      try { u = parseEcoUrl(xhr.__fbUrl || ''); } catch (e) { /* 忽略 */ }
      if (u && isEcoAdUrl(u) && emptyBody(xhr, u)) {
        setTimeout(function () {
          fireXhr(xhr, 'readystatechange');
          fireXhr(xhr, 'load');
          fireXhr(xhr, 'loadend');
        }, 0);
        return;
      }
      return nativeSend.apply(this, arguments);
    };
    opened.__fb = true;
    sent.__fb = true;
    try { XP.open = opened; XP.send = sent; XP.__fb = true; } catch (e) { /* 忽略 */ }
  }

  function patchFetch() {
    var nativeFetch = W.fetch;
    if (typeof nativeFetch !== 'function' || nativeFetch.__fb) return;
    var NativeResponse = W.Response;
    function emptyResponse() {
      try {
        if (typeof NativeResponse === 'function') {
          return new NativeResponse('{}', {
            status: 200, statusText: 'OK',
            headers: {'Content-Type': 'application/json'}
          });
        }
      } catch (e) { /* 忽略 */ }
      return null;
    }
    var wrapped = function (input, init) {
      var url = '';
      try {
        if (typeof input === 'string') url = input;
        else if (input && typeof input.url === 'string') url = input.url;
        else if (input && typeof input.href === 'string') url = input.href;
      } catch (e) { /* 忽略 */ }
      var u = parseEcoUrl(url);
      if (u && isEcoAdUrl(u)) {
        var r = emptyResponse();
        if (r) return Promise.resolve(r);
      }
      var p = nativeFetch.apply(this, arguments);
      if (!u || !isEcoHost(u.hostname)) return p;
      return p.catch(function (err) {
        try { if (err && err.name === 'AbortError') return Promise.reject(err); } catch (e) { /* 忽略 */ }
        var r2 = emptyResponse();
        if (r2) return r2;
        return Promise.reject(err);
      });
    };
    wrapped.__fb = true;
    try { wrapped.toString = function () { return 'function fetch() { [native code] }'; }; } catch (e) { /* 忽略 */ }
    try { W.fetch = wrapped; } catch (e) { /* 忽略 */ }
  }

  function patchBeacon() {
    try {
      var nav = W.navigator;
      if (!nav || typeof nav.sendBeacon !== 'function' || nav.sendBeacon.__fb) return;
      var nativeBeacon = nav.sendBeacon;
      var patched = function (url) {
        var u = parseEcoUrl(url);
        if (u && isEcoAdUrl(u)) return true;
        return nativeBeacon.apply(this, arguments);
      };
      patched.__fb = true;
      nav.sendBeacon = patched;
    } catch (e) { /* 忽略 */ }
  }

  // 图片被拦后补 1x1 透明图，别留破图
  function patchImage() {
    on(D, 'error', function (ev) {
      var el = ev && ev.target;
      if (!el || el.tagName !== 'IMG' || el.__fbBlank) return;
      var src = el.currentSrc || el.src || '';
      var u = parseEcoUrl(src);
      if (!u || !isEcoAdUrl(u)) return;
      el.__fbBlank = true;
      try { el.src = BLANK_GIF; } catch (e) { /* 忽略 */ }
    }, true);
  }

  // 不认 $redirect 时视频广告会直接触发 error，换成 1 秒空白视频让它走完流程
  function isEcoMediaAd(u) {
    if (!u || !u.hostname || !isEcoHost(u.hostname)) return false;
    if (isEcoAdUrl(u)) return true;
    // 正常视频 CDN 出错别乱换；其余字节/B站域名上的失败媒体按广告兜底
    var h = u.hostname.toLowerCase();
    var normal = ['bilivideo.com', 'bilivideo.cn', 'douyinvod.com', 'douyincdn.com',
      'ixiguavideo.com', 'zjcdn.com'];
    for (var i = 0; i < normal.length; i++) {
      var s = normal[i];
      if (h === s || h.slice(-(s.length + 1)) === '.' + s) return false;
    }
    return true;
  }

  function patchMedia() {
    on(D, 'error', function (ev) {
      var el = ev && ev.target;
      if (!el) return;
      if (el.tagName === 'SOURCE' && el.parentNode) el = el.parentNode;
      if (!el || (el.tagName !== 'VIDEO' && el.tagName !== 'AUDIO')) return;
      if (el.__fbBlank) return;
      var src = el.currentSrc || el.src || '';
      if (!src && el.querySelectorAll) {
        var ss = el.querySelectorAll('source');
        if (ss && ss.length) src = ss[ss.length - 1].src || '';
      }
      var u = parseEcoUrl(src);
      if (!isEcoMediaAd(u)) return;
      el.__fbBlank = true;
      try {
        el.src = BLANK_MP4;
        if (typeof el.load === 'function') el.load();
        var pr = typeof el.play === 'function' ? el.play() : null;
        if (pr && typeof pr.catch === 'function') pr.catch(function () {});
      } catch (e) { /* 忽略 */ }
    }, true);
  }

  function initEmptyRedirect() {
    patchFetch();
    patchXhr();
    patchBeacon();
    patchImage();
    patchMedia();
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
    try { nodes = D.querySelectorAll(AD_CANDIDATE_SELECTOR); } catch (e) { return 0; }
    var n = 0;
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el === D.body || el === D.documentElement) continue;
      var tag = el.tagName;
      if (tag === 'MAIN' || tag === 'ARTICLE') continue;
      if (adSeen && adSeen.has(el)) continue;
      if (!adSeen && el.__fbAd) continue;
      if (!isAdSlot(el)) continue;
      if (el.querySelector && el.querySelector('main, article, [role="main"]')) continue;
      var r;
      try { r = el.getBoundingClientRect(); } catch (e) { r = null; }
      if (r && r.width * r.height > W.innerWidth * W.innerHeight * 0.6) continue;
      if (adSeen) adSeen.add(el); else el.__fbAd = 1;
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


  /* ================= 6. 界面优化 ================= */

  // 这些站的文章页默认精简界面；手动恢复原样后会记住
  var CLEAN_DEFAULT_HOSTS = [
    'zhihu.com', 'csdn.net', 'jianshu.com', 'juejin.cn', 'cnblogs.com',
    '51cto.com', 'segmentfault.com', 'oschina.net', 'infoq.cn', 'ithome.com',
    'mp.weixin.qq.com'
  ];

  // 只删干扰元素、保留原站配色和字体，排版只做轻微收放。
  // 站点专有选择器挂到对应 host 类上，避免在别的站碰巧撞类名。
  var CLEAN_CSS = [
    'html.fb-clean-mode #mainBox, html.fb-clean-mode .blog-content-box, html.fb-clean-mode .Question-mainColumn, html.fb-clean-mode .QuestionAnswer-content, html.fb-clean-mode .Post-Main, html.fb-clean-mode .Post-RichTextContainer, html.fb-clean-mode article, html.fb-clean-mode main { width: auto !important; max-width: 100% !important; margin-left: auto !important; margin-right: auto !important; }',
    'html.fb-clean-mode #article_content, html.fb-clean-mode .blog-content-box { height: auto !important; max-height: none !important; overflow: visible !important; }',
    'html.fb-clean-mode img { max-width: 100% !important; height: auto !important; }',
    'html.fb-clean-mode video, html.fb-clean-mode iframe { max-width: 100% !important; }',
    'html.fb-clean-mode pre { max-width: 100% !important; overflow-x: auto !important; }',
    'html.fb-clean-mode table { max-width: 100% !important; display: block !important; overflow-x: auto !important; }',
    // 通用干扰区；.sidebar / .side-bar 交给脚本判定，文档站导航栏不硬删
    'html.fb-clean-mode body > footer, html.fb-clean-mode body > aside, html.fb-clean-mode [role="complementary"] { display: none !important; }',
    'html.fb-clean-mode [data-fb-clean-noise], html.fb-clean-mode .share-toolbar, html.fb-clean-mode .social-share, html.fb-clean-mode .related-posts, html.fb-clean-mode .recommend-list { display: none !important; }',
    // 知乎：只清侧栏、推荐流和 App 引导，赞同/评论/收藏操作栏保留
    'html.fb-clean-mode.fb-clean-zhihu .GlobalSideBar, html.fb-clean-mode.fb-clean-zhihu .Question-sideColumn, html.fb-clean-mode.fb-clean-zhihu .Post-Side, html.fb-clean-mode.fb-clean-zhihu .RecommendationList, html.fb-clean-mode.fb-clean-zhihu .TopstoryItem--advertCard, html.fb-clean-mode.fb-clean-zhihu .Pc-word, html.fb-clean-mode.fb-clean-zhihu .MobileAppPromotion, html.fb-clean-mode.fb-clean-zhihu .OpenAppButton { display: none !important; }',
    // CSDN：保留顶栏、评论和正文底部工具，只清侧栏/推荐/登录遮挡/页脚
    'html.fb-clean-mode.fb-clean-csdn .blog_container_aside, html.fb-clean-mode.fb-clean-csdn .recommend-box, html.fb-clean-mode.fb-clean-csdn .csdn-side-toolbar, html.fb-clean-mode.fb-clean-csdn .pulllog-box, html.fb-clean-mode.fb-clean-csdn .hide-article-box, html.fb-clean-mode.fb-clean-csdn .template-box, html.fb-clean-mode.fb-clean-csdn .blog-footer-bottom, html.fb-clean-mode.fb-clean-csdn .blog-footer, html.fb-clean-mode.fb-clean-csdn .passport-login-container { display: none !important; }',
    // 微信公众号文章：保留底部点赞/分享工具条
    'html.fb-clean-mode.fb-clean-weixin .rich_media_area_extra, html.fb-clean-mode.fb-clean-weixin #js_pc_qr_code, html.fb-clean-mode.fb-clean-weixin .qr_code_pc { display: none !important; }',
    '#fb-clean-toggle { position: fixed !important; right: 14px !important; bottom: 18px !important; z-index: 2147483647 !important; width: 42px !important; height: 42px !important; padding: 0 !important; display: none; align-items: center; justify-content: center; border-radius: 50% !important; border: 1px solid rgba(128,128,128,.35) !important; background: rgba(30,30,46,.78) !important; color: #fff !important; font: 600 14px/1 -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif !important; box-shadow: 0 2px 10px rgba(0,0,0,.22) !important; opacity: .78; cursor: pointer; -webkit-tap-highlight-color: transparent; }',
    '#fb-clean-toggle.on { background: #0969da !important; opacity: .92; }',
    '#fb-clean-toggle:active { transform: scale(.94); }'
  ].join('\n');

  var cleanState = false;
  var cleanReady = false;
  var cleanButton = null;
  var lastCleanSync = 0;

  function cleanPrefs() {
    var raw = store('clean-mode');
    if (!raw) return { on: [], off: [] };
    try {
      if (typeof raw === 'string') raw = JSON.parse(raw);
      return {
        on: Array.isArray(raw.on) ? raw.on : [],
        off: Array.isArray(raw.off) ? raw.off : []
      };
    } catch (e) { return { on: [], off: [] }; }
  }

  function cleanHostIs(h, domain) {
    return h === domain || h.slice(-(domain.length + 1)) === '.' + domain;
  }

  function cleanDefaultHost() {
    var h = HOST.toLowerCase();
    for (var i = 0; i < CLEAN_DEFAULT_HOSTS.length; i++) {
      if (cleanHostIs(h, CLEAN_DEFAULT_HOSTS[i])) return true;
    }
    return false;
  }

  function cleanSiteKey() {
    var h = HOST.toLowerCase();
    if (cleanHostIs(h, 'zhihu.com')) return 'zhihu';
    if (cleanHostIs(h, 'csdn.net')) return 'csdn';
    if (h === 'mp.weixin.qq.com') return 'weixin';
    return '';
  }

  function markCleanSite() {
    var site = cleanSiteKey();
    if (!site || !D.documentElement) return;
    try { D.documentElement.classList.add('fb-clean-' + site); } catch (e) { /* 忽略 */ }
  }

  function cleanRemember(on) {
    var prefs = cleanPrefs();
    prefs.on = prefs.on.filter(function (x) { return x !== HOST; });
    prefs.off = prefs.off.filter(function (x) { return x !== HOST; });
    (on ? prefs.on : prefs.off).push(HOST);
    store('clean-mode', JSON.stringify(prefs));
  }

  function injectCleanCss() {
    markCleanSite();
    if (D.getElementById('fb-clean-css')) return true;
    var parent = D.head || D.documentElement;
    if (!parent) return false;
    var st = D.createElement('style');
    st.id = 'fb-clean-css';
    st.textContent = CLEAN_CSS;
    parent.appendChild(st);
    return true;
  }

  // 通用 .sidebar/.side-bar 里可能是文档站的正经导航，只有明显是页面外围侧栏才删
  function markCleanSidebars() {
    if (!cleanState || !D.body) return;
    var candidate = cleanCandidate();
    var nodes;
    try { nodes = D.querySelectorAll('.sidebar, .side-bar'); } catch (e) { return; }
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (!el || el === D.body || el === D.documentElement || el === candidate) continue;
      if (candidate) {
        if ((el.contains && el.contains(candidate)) ||
            (candidate.contains && candidate.contains(el))) continue;
      }
      if (el.tagName === 'NAV' || (el.getAttribute && el.getAttribute('role') === 'navigation')) continue;
      if (el.closest && el.closest('article, main, [role="main"]')) continue;
      if (el.querySelector && el.querySelector('nav, [role="navigation"], main, article')) continue;
      try { el.setAttribute('data-fb-clean-noise', ''); } catch (e) { /* 忽略 */ }
    }
  }

  function clearCleanSidebars() {
    var nodes;
    try { nodes = D.querySelectorAll('[data-fb-clean-noise]'); } catch (e) { return; }
    for (var i = 0; i < nodes.length; i++) {
      try { nodes[i].removeAttribute('data-fb-clean-noise'); } catch (e) { /* 忽略 */ }
    }
  }

  function cleanCandidate() {
    var h = HOST.toLowerCase();
    var selectors;
    if (cleanHostIs(h, 'zhihu.com')) {
      selectors = ['.Post-RichTextContainer', '.QuestionAnswer-content', '.Post-Main'];
    } else if (cleanHostIs(h, 'csdn.net')) {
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

  function updateCleanButton(show) {
    if (!cleanButton) return;
    cleanButton.style.display = show ? 'flex' : 'none';
    cleanButton.textContent = cleanState ? '原' : '简';
    cleanButton.classList.toggle('on', cleanState);
    cleanButton.setAttribute('aria-label', cleanState ? '恢复原界面' : '精简界面');
    cleanButton.setAttribute('title', cleanState ? '恢复原界面' : '精简界面');
  }

  function ensureCleanButton() {
    if (cleanButton || !D.body) return;
    var btn = D.createElement('button');
    btn.id = 'fb-clean-toggle';
    btn.type = 'button';
    btn.textContent = '简';
    btn.setAttribute('aria-label', '精简界面');
    btn.setAttribute('title', '精简界面');
    btn.addEventListener('click', function (e) {
      try { e.preventDefault(); e.stopPropagation(); } catch (err) { /* 忽略 */ }
      setCleanMode(!cleanState, true);
    }, true);
    D.body.appendChild(btn);
    cleanButton = btn;
  }

  function setCleanMode(on, remember) {
    cleanState = !!on;
    try {
      D.documentElement.classList.toggle('fb-clean-mode', cleanState);
    } catch (e) { /* 忽略 */ }
    if (cleanState) markCleanSidebars();
    else clearCleanSidebars();
    updateCleanButton(!!cleanCandidate());
    if (remember) cleanRemember(cleanState);
  }

  function syncCleanMode() {
    if (!D.body) return;
    injectCleanCss();
    ensureCleanButton();
    var has = !!cleanCandidate();
    if (!has) {
      if (cleanState) setCleanMode(false, false);
      updateCleanButton(false);
      return;
    }
    if (!cleanReady) {
      cleanReady = true;
      var prefs = cleanPrefs();
      var want = prefs.on.indexOf(HOST) !== -1 ||
        (cleanDefaultHost() && prefs.off.indexOf(HOST) === -1);
      setCleanMode(want, false);
      return;
    }
    if (cleanState) markCleanSidebars();
    updateCleanButton(true);
  }

  function maybeSyncCleanMode() {
    var now = Date.now();
    if (now - lastCleanSync < 700) return;
    lastCleanSync = now;
    syncCleanMode();
  }

  function toggleCleanMode() {
    if (!cleanState && !cleanCandidate()) return;
    setCleanMode(!cleanState, true);
  }

  function initCleanMode() {
    injectCleanCss();
    if (D.body) {
      ensureCleanButton();
      syncCleanMode();
    } else {
      on(D, 'DOMContentLoaded', function () {
        ensureCleanButton();
        syncCleanMode();
      });
    }
    setTimeout(syncCleanMode, 800);
    setTimeout(syncCleanMode, 2200);
    setTimeout(syncCleanMode, 4500);
    registerMenu('切换界面优化', toggleCleanMode);
  }

  /* ================= 启动 ================= */

  function boot() {
    if (disabledHere()) return;

    initEmptyRedirect();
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
        maybeSyncCleanMode();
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


    initCleanMode();
    registerMenu('在这儿出问题了？停用本扩展', disableHere);
  }

  try {
    boot();
  } catch (e) {
    // 任何异常都不该让页面卡住
  }
})();
