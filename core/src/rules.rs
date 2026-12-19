//! 规则解析。与 fusionblock/rules.py 逐条对齐：同一行输入必须得到同样的规则。

use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::sync::OnceLock;

pub const MAXLEN: usize = 8000;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Kind {
    Net,
    Path,
    Exc,
    ExcPath,
}

#[derive(Clone, Debug)]
pub struct Rule {
    pub kind: Kind,
    pub domain: String,
    pub mods: Vec<String>,
    pub raw: std::rc::Rc<str>,
}

impl Rule {
    pub fn is_net(&self) -> bool {
        self.kind == Kind::Net
    }
    pub fn is_exc(&self) -> bool {
        self.kind == Kind::Exc
    }
    /// 不带修饰符的纯域名规则：拦该域及全部子域
    pub fn is_global_domain(&self) -> bool {
        self.kind == Kind::Net && self.mods.is_empty()
    }
    pub fn has(&self, m: &str) -> bool {
        self.mods.iter().any(|x| x == m)
    }
    pub fn has_prefix(&self, p: &str) -> bool {
        self.mods.iter().any(|x| x.starts_with(p))
    }
}

#[derive(Default)]
pub struct Parsed {
    pub net: Vec<Rule>,
    pub exc: Vec<Rule>,
    pub cosmetic: Vec<String>,
    pub raw: Vec<std::rc::Rc<str>>,
    /// 域名 -> 声明过它的源编号位图（去重前统计，给 Lite 的跨源共识用）。
    /// 用 u64 位图而不是 HashSet：50 万个域名，每个都建一个 HashSet 就是 50 万次分配。
    pub domain_sources: HashMap<String, u64>,
    /// 源编号 -> 源文件名。52 万条规则共用一个编号，不再每条存一份文件名
    pub source_names: Vec<String>,
    pub stats: Stats,
}

#[derive(Default)]
pub struct Stats {
    order: Vec<String>,
    map: HashMap<String, i64>,
}

impl Stats {
    pub fn add(&mut self, key: &str, n: i64) {
        if let Some(v) = self.map.get_mut(key) {
            *v += n;
        } else {
            self.order.push(key.to_string());
            self.map.insert(key.to_string(), n);
        }
    }
    pub fn is_empty(&self) -> bool {
        self.order.is_empty()
    }
    pub fn entries(&self) -> Vec<(&str, i64)> {
        self.order
            .iter()
            .map(|k| (k.as_str(), self.map[k]))
            .collect()
    }
}

fn hosts_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(?:0\.0\.0\.0|127\.0\.0\.1|::1)\s+(\S+)\s*$").unwrap())
}
fn bare_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(?:[a-z0-9](?:[a-z0-9_-]*[a-z0-9])?\.)+[a-z]{2,}$").unwrap())
}
fn dom_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\|\|([^\^/$|]+)\^(\$[^\s]*)?$").unwrap())
}
fn dom_path_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\|\|([^\^/$|]+)([/^].*)$").unwrap())
}
fn url_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^[|]?https?://([^/^]+)").unwrap())
}
fn ub_proc_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(.*?)#\$#([a-z][a-z0-9-]*)(?::[a-z-]+)?(?:\s+(.*))?$").unwrap())
}

fn has_text_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(.*?)##\^script:has-text\((.*)\)$").unwrap())
}

fn scriptlet_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"^[^#]+#%#//scriptlet\('(?:[^'\\]|\\.)*'(?:, '(?:[^'\\]|\\.)*')*\)$").unwrap()
    })
}

fn scriptlet_name_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"//scriptlet\('([^']*)'").unwrap())
}

const COS_MARKERS: [&str; 8] = ["#@?#", "#@$#", "#@%#", "#@#", "#?#", "#$#", "#%#", "##"];

/// uBO 的 #$# 过程名（上游出现过的全集）；不在表里的 #$# 是 CSS 注入
const UBO_PROCS: [&str; 34] = [
    "hide-if-matches-xpath", "abort-on-property-read", "abort-current-inline-script",
    "override-property-read", "abort-on-property-write", "replace-fetch-response",
    "prevent-listener", "replace-outbound-value", "hide-if-contains", "json-prune",
    "hide-if-contains-visible-text", "replace-argument", "prevent-element-src-loading",
    "prevent-window-open", "json-override", "simulate-mouse-event", "timer-override",
    "cookie-remover", "replace-xhr-response", "race", "hide-if-canvas-contains",
    "skip-video", "abort-on-iframe-property-read", "hide-if-contains-and-matches-style",
    "event-override", "hide-if-has-and-matches-style", "hide-if-shadow-contains",
    "blob-override", "strip-fetch-query-parameter", "array-override",
    "tmp-empty-gam-response", "abort-on-iframe-property-write", "use-blob", "map-override",
];

/// AdGuard 脚本库里确实存在同名实现的过程
const ADG_PROCS: [&str; 6] = [
    "abort-on-property-read", "abort-on-property-write", "abort-current-inline-script",
    "json-prune", "prevent-element-src-loading", "prevent-window-open",
];

/// AdGuard 脚本库的全部过程名（AdguardTeam/Scriptlets 源文件名）
const ADG_SCRIPTLETS: [&str; 114] = [
    "abort-current-inline-script", "abort-on-property-read", "abort-on-property-write",
    "abort-on-stack-trace", "adjust-setinterval", "adjust-settimeout", "adobe-analytics",
    "adobe-tags", "adobe-target", "adobe-visitor", "amazon-apstag", "call-nothrow",
    "chartbeat", "close-window", "cxense", "debug-current-inline-script",
    "debug-on-property-read", "debug-on-property-write", "didomi-loader", "dir-string",
    "disable-newtab-links", "evaldata-prune", "fingerprintjs2", "fingerprintjs3",
    "freewheel-admanager", "gemius", "google-analytics", "google-analytics-ga",
    "google-ima3", "google-ima3-dai", "googlesyndication-adsbygoogle",
    "googletagservices-gpt", "hide-in-shadow-dom", "href-sanitizer",
    "inject-css-in-shadow-dom", "jad", "json-prune", "json-prune-fetch-response",
    "json-prune-xhr-response", "kameleoon", "log", "log-addeventlistener", "log-eval",
    "log-on-stack-trace", "m3u-prune", "matomo", "metrika-yandex-tag",
    "metrika-yandex-watch", "naver-wcslog", "no-protected-audience", "no-topics",
    "noeval", "nowebrtc", "optimizely", "pardot-1.0", "piano-analytics", "prebid",
    "prevent-addeventlistener", "prevent-adfly", "prevent-bab", "prevent-canvas",
    "prevent-constructor", "prevent-element-src-loading", "prevent-eval-if",
    "prevent-fab-3.2.0", "prevent-fetch", "prevent-innerhtml", "prevent-navigation",
    "prevent-popads-net", "prevent-refresh", "prevent-requestanimationframe",
    "prevent-setinterval", "prevent-settimeout", "prevent-window-open", "prevent-xhr",
    "remove-attr", "remove-class", "remove-cookie", "remove-in-shadow-dom",
    "remove-node-text", "remove-request-query-parameter", "scorecardresearch-beacon",
    "sensors-analytics", "set-attr", "set-constant", "set-cookie", "set-cookie-reload",
    "set-local-storage-item", "set-popads-dummy", "set-session-storage-item", "spoof-css",
    "trusted-click-element", "trusted-create-element", "trusted-dispatch-event",
    "trusted-json-set", "trusted-json-set-fetch-response", "trusted-json-set-xhr-response",
    "trusted-prevent-xhr", "trusted-prune-inbound-object", "trusted-replace-argument",
    "trusted-replace-fetch-response", "trusted-replace-node-text",
    "trusted-replace-outbound-text", "trusted-replace-xhr-response", "trusted-set-attr",
    "trusted-set-constant", "trusted-set-cookie", "trusted-set-cookie-reload",
    "trusted-set-local-storage-item", "trusted-set-session-storage-item",
    "trusted-suppress-native-method", "vwo", "wurfl", "xml-prune",
];

/// 这个过程名是否在 AdGuard 脚本库里
pub fn adg_scriptlet(name: &str) -> bool {
    adg_has_scriptlet(name)
}

fn adg_has_scriptlet(name: &str) -> bool {
    ADG_SCRIPTLETS.iter().any(|x| *x == name)
}

fn is_ubo_proc(name: &str) -> bool {
    UBO_PROCS.contains(&name)
}

fn is_adg_proc(name: &str) -> bool {
    ADG_PROCS.contains(&name)
}

/// 按逗号切 uBO 的过程参数，引号和正则里的逗号不算分隔
fn js_args(s: &str) -> Option<Vec<String>> {
    let mut out: Vec<String> = Vec::new();
    let mut cur = String::new();
    let mut quote: Option<char> = None;
    let mut esc = false;
    for ch in s.chars() {
        if esc {
            cur.push(ch);
            esc = false;
            continue;
        }
        if ch == '\\' {
            cur.push(ch);
            esc = true;
            continue;
        }
        if let Some(q) = quote {
            if ch == q {
                quote = None;
            }
            cur.push(ch);
            continue;
        }
        if ch == '\'' || ch == '"' || ch == '/' {
            quote = Some(ch);
            cur.push(ch);
            continue;
        }
        if ch == ',' {
            out.push(cur.clone());
            cur.clear();
            continue;
        }
        cur.push(ch);
    }
    if quote.is_some() {
        return None;
    }
    out.push(cur);
    Some(out.into_iter().map(|x| x.trim().to_string()).collect())
}

/// 空格分参数，引号内的空格不算
fn ws_args(s: &str) -> Option<Vec<String>> {
    let mut out: Vec<String> = Vec::new();
    let mut cur = String::new();
    let mut quote: Option<char> = None;
    for ch in s.chars() {
        if let Some(q) = quote {
            if ch == q {
                quote = None;
            } else {
                cur.push(ch);
            }
            continue;
        }
        if ch == '\'' || ch == '"' {
            quote = Some(ch);
            continue;
        }
        if ch.is_whitespace() {
            if !cur.is_empty() {
                out.push(cur.clone());
                cur.clear();
            }
            continue;
        }
        cur.push(ch);
    }
    if quote.is_some() {
        return if out.is_empty() { None } else { Some(out) };
    }
    if !cur.is_empty() {
        out.push(cur);
    }
    Some(out)
}

/// `domain#$#proc a b` -> `domain#%#//scriptlet('proc', 'a', 'b')`
fn convert_proc(line: &str, st: &mut Stats) -> String {
    let caps = match ub_proc_re().captures(line) {
        Some(c) => c,
        None => {
            if line.contains('{') {
                return line.to_string();
            }
            st.add("uBO过程丢弃", 1);
            return String::new();
        }
    };
    let domain = caps.get(1).map(|x| x.as_str()).unwrap_or("");
    let proc = caps.get(2).map(|x| x.as_str()).unwrap_or("");
    let args = caps.get(3).map(|x| x.as_str()).unwrap_or("").trim();
    if !is_ubo_proc(proc) {
        if args.contains(';') && !args.contains('{') {
            st.add("uBO过程丢弃", 1);
            return String::new();
        }
        return line.to_string();
    }
    if line.starts_with("#@") || line.contains("#@$#") || args.contains(';') || !is_adg_proc(proc) {
        st.add("uBO过程丢弃", 1);
        return String::new();
    }
    let mut vals: Vec<String> = vec![proc.to_string()];
    vals.extend(ws_args(args).unwrap_or_default());
    st.add("uBO过程转换", 1);
    let quoted = vals
        .iter()
        .map(|v| format!("'{}'", v))
        .collect::<Vec<_>>()
        .join(", ");
    format!("{}#%#//scriptlet({})", domain, quoted)
}

/// `domain##^script:has-text(X)` -> `domain$$script[tag-content="X"]`
fn convert_has_text(line: &str, st: &mut Stats) -> String {
    let caps = match has_text_re().captures(line) {
        Some(c) => c,
        None => {
            st.add("uBO过程丢弃", 1);
            return String::new();
        }
    };
    let domain = caps.get(1).map(|x| x.as_str()).unwrap_or("");
    let body = caps.get(2).map(|x| x.as_str()).unwrap_or("");
    if body.contains('"') || body.trim().is_empty() {
        st.add("uBO过程丢弃", 1);
        return String::new();
    }
    st.add("uBO过程转换", 1);
    format!("{}$$script[tag-content=\"{}\"]", domain, body)
}

/// 写法合规且过程名真的是 AdGuard 有的，这行才不是死规则
fn scriptlet_ok(line: &str) -> bool {
    if !scriptlet_re().is_match(line) {
        return false;
    }
    let name = match scriptlet_name_re().captures(line) {
        Some(c) => c.get(1).map(|x| x.as_str()).unwrap_or(""),
        None => return false,
    };
    adg_has_scriptlet(name.strip_prefix("ubo-").unwrap_or(name))
}

/// None 表示不是元素隐藏规则；Some(true) 留，Some(false) 语法错。
fn cosmetic_ok(l: &str) -> Option<bool> {
    let i = l.find('#')?;
    let rest = &l[i..];
    let marker = COS_MARKERS.iter().find(|m| rest.starts_with(**m))?;
    Some(!rest[marker.len()..].trim().is_empty())
}

fn cos_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"##|#@#|#\$#|#%#|#\?#").unwrap())
}
fn ub_js_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(.*?)##\+js\(([^)]*)\)(.*)$").unwrap())
}
fn tail_mod_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^[a-z0-9_.~/=,-]+$").unwrap())
}

pub fn norm_host(s: &str) -> String {
    s.to_lowercase().trim_end_matches('.').to_string()
}

/// 等价于 `^(?:[a-z0-9](?:[a-z0-9_-]*[a-z0-9])?\.)+[a-z]{2,}$`，
/// 手写是为了躲开每行一次正则。输入已经过 norm_host，全是小写。
fn is_bare_domain(s: &str) -> bool {
    if s.is_empty() || s.len() > 253 {
        return false;
    }
    let mut labels = s.split('.').peekable();
    let mut count = 0usize;
    let mut last = "";
    while let Some(lb) = labels.next() {
        if labels.peek().is_none() {
            last = lb;
            break;
        }
        let b = lb.as_bytes();
        if b.is_empty() {
            return false;
        }
        let head = b[0];
        let tail = b[b.len() - 1];
        let alnum = |c: u8| c.is_ascii_lowercase() || c.is_ascii_digit();
        if !alnum(head) || !alnum(tail) {
            return false;
        }
        if !b.iter().all(|&c| alnum(c) || c == b'_' || c == b'-') {
            return false;
        }
        count += 1;
    }
    if count == 0 || last.len() < 2 {
        return false;
    }
    last.bytes().all(|c| c.is_ascii_lowercase())
}

/// `0.0.0.0 host` / `127.0.0.1 host` / `::1 host`，只认单个 host
fn hosts_host(l: &str) -> Option<&str> {
    let rest = l
        .strip_prefix("0.0.0.0")
        .or_else(|| l.strip_prefix("127.0.0.1"))
        .or_else(|| l.strip_prefix("::1"))?;
    let after = rest.trim_start_matches(|c: char| c.is_whitespace());
    if after.len() == rest.len() {
        return None;
    }
    let mut it = after.split_ascii_whitespace();
    let host = it.next()?;
    if it.next().is_some() {
        return None;
    }
    Some(host)
}

/// 拆 `||` 后面的域名与尾巴：域名到第一个 `^ / $ |` 为止
fn split_dom(body: &str) -> Option<(&str, &str)> {
    let s = body.strip_prefix("||")?;
    let idx = s
        .as_bytes()
        .iter()
        .position(|c| matches!(c, b'^' | b'/' | b'$' | b'|'))?;
    if idx == 0 {
        return None;
    }
    Some((&s[..idx], &s[idx..]))
}

/// 把路径规则尾部的 `$important` 拆出来。拆不动就原样返回。
fn split_tail_modifiers(rest: &str) -> (String, Vec<String>) {
    if !rest.contains('$') {
        return (rest.to_string(), Vec::new());
    }
    let idx = rest.rfind('$').unwrap();
    let head = &rest[..idx];
    let tail = &rest[idx + 1..];
    if head.is_empty() || tail.is_empty() {
        return (rest.to_string(), Vec::new());
    }
    if !tail.split(',').all(tail_mod_ok) {
        return (rest.to_string(), Vec::new());
    }
    (head.to_string(), parse_modifiers(Some(tail)))
}

/// 等价于 `^[a-z0-9_.~/=,-]+$`，不分配
fn tail_mod_ok(t: &str) -> bool {
    !t.is_empty()
        && t.bytes().all(|c| {
            let c = c.to_ascii_lowercase();
            c.is_ascii_lowercase() || c.is_ascii_digit() || matches!(c, b'_' | b'.' | b'~' | b'/' | b'=' | b',' | b'-')
        })
}

fn parse_modifiers(group: Option<&str>) -> Vec<String> {
    match group {
        None => Vec::new(),
        Some(g) => {
            let body = g.strip_prefix('$').unwrap_or(g);
            let mut out: Vec<String> = Vec::new();
            for tok in body.split(',') {
                if !tok.is_empty() && !out.iter().any(|x| x == tok) {
                    out.push(tok.to_string());
                }
            }
            out
        }
    }
}

fn scriptlet_map(name: &str) -> Option<&'static str> {
    Some(match name {
        "acis" => "abort-current-inline-script",
        "abort-current-script" => "abort-current-inline-script",
        "aopr" => "abort-on-property-read",
        "aopw" => "abort-on-property-write",
        "set" => "set-constant",
        "set-constant" => "set-constant",
        "trusted-click-element" => "trusted-click-element",
        "trusted-set-attribute" => "trusted-set-attr",
        "json-prune" => "json-prune",
        "json-prune-fetch-response" => "json-prune-fetch-response",
        "json-prune-xhr-response" => "json-prune-xhr-response",
        "remove-class" => "remove-class",
        "remove-attr" => "remove-attr",
        "remove-cookie" => "remove-cookie",
        "nowebrtc" => "nowebrtc",
        "noeval" => "noeval",
        "prevent-fetch" => "prevent-fetch",
        "prevent-xhr" => "prevent-xhr",
        "window.open-defuser" => "prevent-window-open",
        "set-cookie" => "set-cookie",
        "log" => "log",
        "spoof-css" => "spoof-css",
        "href-sanitizer" => "href-sanitizer",
        "trusted-replace-node-text" => "trusted-replace-node-text",
        _ => return None,
    })
}

/// `##+js(acis, X)` -> `#%#//scriptlet('abort-current-inline-script', 'X')`
fn convert_ublock(line: &str, st: &mut Stats) -> String {
    let i = match line.find("##+js(") {
        Some(i) => i,
        None => return line.to_string(),
    };
    let head = &line[..i];
    let body = &line[i + 6..];
    let j = match body.rfind(')') {
        Some(j) => j,
        None => return line.to_string(),
    };
    let tail = &body[j + 1..];
    let body = &body[..j];
    let parts = match js_args(body) {
        Some(p) => p,
        None => {
            st.add("scriptlet丢弃", 1);
            return String::new();
        }
    };
    if parts.is_empty() || parts[0].is_empty() {
        st.add("scriptlet丢弃", 1);
        return String::new();
    }
    let mapped = match scriptlet_map(&parts[0]) {
        Some(m) if adg_has_scriptlet(m) => m,
        _ => {
            st.add("scriptlet未映射", 1);
            return String::new();
        }
    };
    let mut vals: Vec<String> = vec![mapped.to_string()];
    for p in &parts[1..] {
        vals.push(p.trim_matches(|c| c == '\'' || c == '"').to_string());
    }
    if vals.iter().any(|v| v.contains('\'')) {
        st.add("scriptlet丢弃", 1);
        return String::new();
    }
    st.add("scriptlet转换", 1);
    let quoted = vals
        .iter()
        .map(|v| format!("'{}'", v))
        .collect::<Vec<_>>()
        .join(", ");
    format!("{}#%#//scriptlet({}){}", head, quoted, tail)
}

pub struct Parser {
    pub parsed: Parsed,
    seen: HashSet<std::rc::Rc<str>>,
    pub limit: Option<usize>,
}

impl Parser {
    pub fn new(limit: Option<usize>) -> Self {
        Parser {
            parsed: Parsed::default(),
            seen: HashSet::new(),
            limit,
        }
    }

    pub fn feed(&mut self, path: &str, source: &str) {
        let sid = self.intern_source(source);
        let text = std::fs::read(path)
            .map(|b| String::from_utf8_lossy(&b).into_owned())
            .unwrap_or_default();
        let mut n = 0usize;
        for line in text.split_inclusive('\n') {
            if self.line(line, sid) {
                n += 1;
            }
            if let Some(l) = self.limit {
                if n >= l {
                    break;
                }
            }
        }
    }

    pub fn feed_text(&mut self, text: &str, source: &str) {
        let sid = self.intern_source(source);
        for line in text.split_inclusive('\n') {
            self.line(line, sid);
        }
    }

    fn intern_source(&mut self, name: &str) -> u32 {
        if let Some(i) = self.parsed.source_names.iter().position(|n| n == name) {
            return i as u32;
        }
        self.parsed.source_names.push(name.to_string());
        (self.parsed.source_names.len() - 1) as u32
    }

    /// 归不了类的原样留着：AdGuard 解析器认得，动它反而改变语义
    fn keep_raw(&mut self, l: std::rc::Rc<str>) {
        let head = l.split('$').next().unwrap_or("");
        if head.contains(' ') || head.contains('\t') {
            self.parsed.stats.add("注释杂项", 1);
            return;
        }
        self.parsed.raw.push(l);
    }

    fn add_domain(&mut self, domain: &str, mods: Vec<String>, raw: std::rc::Rc<str>, is_exc: bool, sid: u32) {
        let d = norm_host(domain);
        if !is_exc {
            *self.parsed.domain_sources.entry(d.clone()).or_default() |= 1u64 << sid;
        }
        let rule = Rule {
            kind: if is_exc { Kind::Exc } else { Kind::Net },
            domain: d,
            mods,
            raw,
        };
        if is_exc {
            self.parsed.exc.push(rule);
        } else {
            self.parsed.net.push(rule);
        }
    }

    fn add_path(&mut self, domain: &str, _path: &str, mods: Vec<String>, raw: std::rc::Rc<str>, is_exc: bool) {
        let rule = Rule {
            kind: if is_exc { Kind::ExcPath } else { Kind::Path },
            domain: domain.to_string(),
            mods,
            raw,
        };
        if is_exc {
            self.parsed.exc.push(rule);
        } else {
            self.parsed.net.push(rule);
        }
    }

    fn line(&mut self, line: &str, sid: u32) -> bool {
        // 只借用上游文件里的那一行，除非转换真的改了内容，否则不复制
        let trimmed = line.trim().trim_start_matches('\u{feff}');
        if trimmed.is_empty() {
            return false;
        }
        let mut l: std::borrow::Cow<str> = std::borrow::Cow::Borrowed(trimmed);
        if l.is_empty() {
            return false;
        }
        let first = l.chars().next().unwrap();
        if first == '!' || first == '[' {
            return false;
        }
        if l.contains("##+js(") {
            l = std::borrow::Cow::Owned(convert_ublock(&l, &mut self.parsed.stats));
            if l.is_empty() {
                return false;
            }
        }
        if l.contains("#$#") {
            l = std::borrow::Cow::Owned(convert_proc(&l, &mut self.parsed.stats));
            if l.is_empty() {
                return false;
            }
        }
        if l.contains("##^") {
            l = std::borrow::Cow::Owned(convert_has_text(&l, &mut self.parsed.stats));
            if l.is_empty() {
                return false;
            }
        }
        if l.contains("#@#+js(") || l.contains("#@$#") || l.contains("#@#^") {
            self.parsed.stats.add("uBO过程丢弃", 1);
            return false;
        }
        if l.contains("//scriptlet(") && !scriptlet_ok(&l) {
            self.parsed.stats.add("scriptlet丢弃", 1);
            return false;
        }
        if l.len() > MAXLEN && l.chars().count() > MAXLEN {
            self.parsed.stats.add("超长丢弃", 1);
            return false;
        }

        // hosts 行首字符必然是 0 / 1 / :
        if matches!(first, '0' | '1' | ':') {
            let mut cap = hosts_host(&l);
            if cap.is_none() && l.contains('#') {
                let head = l.split('#').next().unwrap().trim_end();
                cap = hosts_host(head);
            }
            if let Some(c) = cap {
                let d = norm_host(c);
                if !d.is_empty() && d.contains('.') {
                    l = std::borrow::Cow::Owned(format!("||{}^", d));
                    self.parsed.stats.add("hosts归一", 1);
                } else {
                    return false;
                }
            }
        }

        // 纯域名行：跨源重复也要记来源，Lite 的跨源共识就靠这里
        if l.starts_with("||") && l.ends_with('^') && l.len() >= 3 {
            *self
                .parsed
                .domain_sources
                .entry(l[2..l.len() - 1].to_string())
                .or_default() |= 1u64 << sid;
        }

        let shared: std::rc::Rc<str> = std::rc::Rc::from(l.as_ref());
        if !self.seen.insert(shared.clone()) {
            self.parsed.stats.add("重复行", 1);
            return false;
        }

        // 元素隐藏规则必含 '#'
        if l.contains('#') && !l.starts_with("||") {
            match cosmetic_ok(&l) {
                Some(true) => {
                    self.parsed.cosmetic.push(l.into_owned());
                    return false;
                }
                Some(false) => {
                    self.parsed.stats.add("语法丢弃", 1);
                    return false;
                }
                None => {}
            }
        }

        let is_exc = l.starts_with("@@");
        let body: &str = if is_exc { &l[2..] } else { &l };

        if body.starts_with("||") {
            if let Some((dom, tail)) = split_dom(&body) {
                // `||dom^`、`||dom^$mods`；`$` 后面不许有空白
                let plain = tail == "^";
                let with_mods = tail
                    .strip_prefix("^$")
                    .filter(|r| !r.bytes().any(|c| c.is_ascii_whitespace()))
                    .map(|_| &tail[1..]);
                if plain || with_mods.is_some() {
                    let mods = parse_modifiers(if plain { None } else { with_mods });
                    let d = dom.to_string();
                    self.add_domain(&d, mods, shared.clone(), is_exc, sid);
                    return true;
                }
                // `||dom/path`、`||dom^/path` 这类带路径的
                if tail.starts_with('/') || tail.starts_with('^') {
                    let (path, mods) = split_tail_modifiers(tail);
                    if path.chars().any(|c| c.is_whitespace()) {
                        self.parsed.stats.add("注释杂项", 1);
                        return false;
                    }
                    let d = norm_host(dom);
                    self.add_path(&d, &path, mods, shared.clone(), is_exc);
                    return true;
                }
            }
            self.keep_raw(shared.clone());
            return true;
        }

        let low8: String = body.chars().take(8).collect::<String>().to_lowercase();
        if body.starts_with("|http") || low8.starts_with("http://") || low8.starts_with("https://") {
            if let Some(m) = url_re().captures(&body) {
                let host = m[1].to_string();
                if host.contains('.') {
                    let rest = &body[m.get(0).unwrap().end()..];
                    let (path, mods) = split_tail_modifiers(rest);
                    if path.chars().any(|c| c.is_whitespace()) {
                        self.parsed.stats.add("注释杂项", 1);
                        return false;
                    }
                    self.add_path(&host.to_lowercase(), &path, mods, shared.clone(), is_exc);
                } else {
                    self.keep_raw(shared.clone());
                }
            } else {
                self.keep_raw(shared.clone());
            }
            return true;
        }

        // 注释杂项 / 纯域名 / 通配符 / dnsmasq
        if first == '#' || l.contains(' ') || l.contains('\t') {
            self.parsed.stats.add("注释杂项", 1);
            return false;
        }
        let (cand, tag): (Vec<String>, &str) = if let Some(stripped) = l.strip_prefix("*.") {
            (vec![stripped.to_string()], "wildcard归一")
        } else if l.starts_with("address=/") && l.ends_with('/') {
            let inner = &l[9..l.len() - 1];
            (inner.split('/').map(|s| s.to_string()).collect(), "dnsmasq归一")
        } else {
            (vec![l.to_string()], "域名归一")
        };

        let mut forms: Vec<String> = Vec::new();
        for c in &cand {
            let c = norm_host(c);
            if !is_bare_domain(&c) {
                forms.clear();
                self.keep_raw(shared.clone());
                return true;
            }
            forms.push(format!("||{}^", c));
        }
        for f in forms {
            let dom = f[2..f.len() - 1].to_string();
            *self.parsed.domain_sources.entry(dom.clone()).or_default() |= 1u64 << sid;
            if self.seen.contains(f.as_str()) {
                self.parsed.stats.add("重复行", 1);
                continue;
            }
            self.parsed.stats.add(tag, 1);
            let raw: std::rc::Rc<str> = std::rc::Rc::from(f.as_str());
            self.seen.insert(raw.clone());
            self.parsed.net.push(Rule {
                kind: Kind::Net,
                domain: dom,
                mods: Vec::new(),
                raw,
            });
        }
        true
    }
}
