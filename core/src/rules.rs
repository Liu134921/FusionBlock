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
    pub raw: String,
    pub source: String,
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
    pub raw: Vec<String>,
    /// 域名 -> 声明过它的源文件名（去重前统计，给 Lite 的跨源共识用）
    pub domain_sources: HashMap<String, HashSet<String>>,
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
fn fix_no_caret() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\|\|[a-z0-9._*-]+$").unwrap())
}

fn fix_lead_dot() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\.[a-z0-9.-]+\^").unwrap())
}

fn fix_bare_ip() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(\d{1,3}(?:\.\d{1,3}){3})\^?(\$[^$]*)?$").unwrap())
}

const COS_MARKERS: [&str; 8] = ["#@?#", "#@$#", "#@%#", "#@#", "#?#", "#$#", "#%#", "##"];

/// 把常见的断写法补成 AdGuard 认得的形式。补不了的留给后面丢。
fn repair(l: &str, st: &mut Stats) -> String {
    if l.starts_with("||") {
        if fix_no_caret().is_match(l) {
            st.add("语法修复", 1);
            return format!("{}^", l);
        }
        return l.to_string();
    }
    if l.starts_with('.') && fix_lead_dot().is_match(l) {
        st.add("语法修复", 1);
        return format!("||{}", &l[1..]);
    }
    if let Some(m) = fix_bare_ip().captures(l) {
        st.add("语法修复", 1);
        let tail = m.get(2).map(|x| x.as_str()).unwrap_or("");
        return format!("||{}^", &m[1]) + tail;
    }
    l.to_string()
}

/// 把 uBO / hosts 里 AdGuard 也认的写法转过来，转不了返回 None。
/// `$network` 去掉即可；`@@/path`、`/path` 补 `*` 变通配；`/正则/` 原样留。
fn convert_raw(l: &str) -> Option<String> {
    if l.contains("$$") {
        return None;
    }
    let mut s = l.to_string();
    if s.contains("$network") {
        let idx = s.find('$')?;
        let head = s[..idx].to_string();
        let mods = s[idx + 1..].to_string();
        let toks: Vec<&str> = mods
            .split(',')
            .filter(|t| !t.is_empty() && *t != "network")
            .collect();
        s = if toks.is_empty() {
            head
        } else {
            format!("{}${}", head, toks.join(","))
        };
        if s.is_empty() {
            return None;
        }
    }
    if s.starts_with("@@/") {
        // 保留原斜杠：@@/a  ->  @@*/a
        return Some(format!("@@*{}", &s[2..]));
    }
    if s.starts_with('/') {
        if s.len() > 2 && s.ends_with('/') {
            return Some(s);
        }
        return Some(format!("*{}", s));
    }
    None
}

/// None 表示不是元素隐藏规则；Some(true) 留，Some(false) 语法错。
fn cosmetic_ok(l: &str) -> Option<bool> {
    let i = l.find('#')?;
    let rest = &l[i..];
    let marker = COS_MARKERS.iter().find(|m| rest.starts_with(**m))?;
    if rest[marker.len()..].trim().is_empty() {
        return Some(false);
    }
    if i == 0 {
        return Some(*marker == "##");
    }
    Some(true)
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

fn is_bare_domain(s: &str) -> bool {
    bare_re().is_match(s)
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
    if !tail.split(',').all(|t| tail_mod_re().is_match(&t.to_lowercase())) {
        return (rest.to_string(), Vec::new());
    }
    (head.to_string(), parse_modifiers(Some(tail)))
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
        "set" => "set-constant",
        "set-constant" => "set-constant",
        "trusted-click-element" => "trusted-click-element",
        "trusted-set-attribute" => "trusted-set-attr",
        "json-prune" => "json-prune",
        "remove-class" => "remove-class",
        "remove-attr" => "remove-attr",
        "nowebrtc" => "nowebrtc",
        "prevent-fetch" => "prevent-fetch",
        "prevent-xhr" => "prevent-xhr",
        "window.open-defuser" => "prevent-window-open",
        "set-cookie" => "cookie-remover",
        _ => return None,
    })
}

fn convert_ublock(line: &str, st: &mut Stats) -> String {
    let m = match ub_js_re().captures(line) {
        Some(m) => m,
        None => return line.to_string(),
    };
    let domain = m.get(1).map(|x| x.as_str()).unwrap_or("");
    let argstr = m.get(2).map(|x| x.as_str()).unwrap_or("");
    let tail = m.get(3).map(|x| x.as_str()).unwrap_or("");
    let parts: Vec<&str> = argstr
        .split(',')
        .map(|s| s.trim())
        .filter(|s| !s.is_empty())
        .collect();
    if parts.is_empty() {
        st.add("scriptlet丢弃", 1);
        return String::new();
    }
    let mapped = match scriptlet_map(parts[0]) {
        Some(x) => x,
        None => {
            st.add("scriptlet未映射", 1);
            return String::new();
        }
    };
    let mut vals: Vec<String> = vec![mapped.to_string()];
    vals.extend(parts[1..].iter().map(|s| s.to_string()));
    let quoted = vals
        .iter()
        .map(|v| format!("'{}'", v.replace('\'', "")))
        .collect::<Vec<_>>()
        .join(", ");
    st.add("scriptlet转换", 1);
    format!("{}#%#//scriptlet({}){}", domain, quoted, tail)
}

pub struct Parser {
    pub parsed: Parsed,
    seen: HashSet<String>,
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
        let text = std::fs::read(path)
            .map(|b| String::from_utf8_lossy(&b).into_owned())
            .unwrap_or_default();
        let mut n = 0usize;
        for line in text.split_inclusive('\n') {
            if self.line(line, source) {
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
        for line in text.split_inclusive('\n') {
            self.line(line, source);
        }
    }

    /// 剩下的是没法归一的杂项：能转成 AdGuard 写法的转，转不了才丢。
    fn keep_raw(&mut self, l: String) {
        match convert_raw(&l) {
            None => self.parsed.stats.add("语法丢弃", 1),
            Some(fixed) => {
                if fixed != l {
                    self.parsed.stats.add("语法转换", 1);
                }
                self.parsed.raw.push(fixed);
            }
        }
    }

    fn add_domain(&mut self, domain: &str, mods: Vec<String>, raw: &str, is_exc: bool, source: &str) {
        let rule = Rule {
            kind: if is_exc { Kind::Exc } else { Kind::Net },
            domain: norm_host(domain),
            mods,
            raw: raw.to_string(),
            source: source.to_string(),
        };
        if !is_exc {
            self.parsed
                .domain_sources
                .entry(rule.domain.clone())
                .or_default()
                .insert(source.to_string());
        }
        if is_exc {
            self.parsed.exc.push(rule);
        } else {
            self.parsed.net.push(rule);
        }
    }

    fn add_path(&mut self, domain: &str, _path: &str, mods: Vec<String>, raw: &str, is_exc: bool, source: &str) {
        let rule = Rule {
            kind: if is_exc { Kind::ExcPath } else { Kind::Path },
            domain: domain.to_string(),
            mods,
            raw: raw.to_string(),
            source: source.to_string(),
        };
        if is_exc {
            self.parsed.exc.push(rule);
        } else {
            self.parsed.net.push(rule);
        }
    }

    fn line(&mut self, line: &str, source: &str) -> bool {
        let mut l = line.trim().to_string();
        if l.is_empty() {
            return false;
        }
        if l.starts_with('\u{feff}') {
            l = l.trim_start_matches('\u{feff}').to_string();
        }
        if l.is_empty() {
            return false;
        }
        l = repair(&l, &mut self.parsed.stats);
        let first = l.chars().next().unwrap();
        if first == '!' || first == '[' {
            return false;
        }
        if l.contains("##+js(") {
            l = convert_ublock(&l, &mut self.parsed.stats);
            if l.is_empty() {
                return false;
            }
        }
        if l.chars().count() > MAXLEN {
            self.parsed.stats.add("超长丢弃", 1);
            return false;
        }

        // hosts 行首字符必然是 0 / 1 / :
        if matches!(first, '0' | '1' | ':') {
            let mut cap = hosts_re().captures(&l);
            if cap.is_none() && l.contains('#') {
                let head = l.split('#').next().unwrap().trim_end();
                cap = hosts_re().captures(head);
            }
            if let Some(c) = cap {
                let d = norm_host(&c[1]);
                if !d.is_empty() && d.contains('.') {
                    l = format!("||{}^", d);
                    self.parsed.stats.add("hosts归一", 1);
                } else {
                    return false;
                }
            }
        }

        // 纯域名行：跨源重复也要记来源，Lite 的跨源共识就靠这里
        if l.starts_with("||") && l.ends_with('^') && l.len() >= 3 {
            self.parsed
                .domain_sources
                .entry(l[2..l.len() - 1].to_string())
                .or_default()
                .insert(source.to_string());
        }

        if self.seen.contains(&l) {
            self.parsed.stats.add("重复行", 1);
            return false;
        }
        self.seen.insert(l.clone());

        // 元素隐藏规则必含 '#'
        if l.contains('#') && !l.starts_with("||") {
            match cosmetic_ok(&l) {
                Some(true) => {
                    self.parsed.cosmetic.push(l);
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
        let body = if is_exc { l[2..].to_string() } else { l.clone() };

        if body.starts_with("||") {
            if let Some(m) = dom_re().captures(&body) {
                let mods = parse_modifiers(m.get(2).map(|x| x.as_str()));
                let d = m[1].to_string();
                let raw = l.clone();
                self.add_domain(&d, mods, &raw, is_exc, source);
                return true;
            }
            if let Some(m) = dom_path_re().captures(&body) {
                let rest = m.get(2).map(|x| x.as_str()).unwrap_or("");
                let (path, mods) = split_tail_modifiers(rest);
                let d = norm_host(&m[1]);
                let raw = l.clone();
                self.add_path(&d, &path, mods, &raw, is_exc, source);
                return true;
            }
            self.keep_raw(l);
            return true;
        }

        let low8: String = body.chars().take(8).collect::<String>().to_lowercase();
        if body.starts_with("|http") || low8.starts_with("http://") || low8.starts_with("https://") {
            if let Some(m) = url_re().captures(&body) {
                let host = m[1].to_string();
                if host.contains('.') {
                    let rest = &body[m.get(0).unwrap().end()..];
                    let (path, mods) = split_tail_modifiers(rest);
                    let raw = l.clone();
                    self.add_path(&host.to_lowercase(), &path, mods, &raw, is_exc, source);
                } else {
                    self.keep_raw(l);
                }
            } else {
                self.keep_raw(l);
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
            (vec![l.clone()], "域名归一")
        };

        let mut forms: Vec<String> = Vec::new();
        for c in &cand {
            let c = norm_host(c);
            if !is_bare_domain(&c) {
                forms.clear();
                self.keep_raw(l);
                return true;
            }
            forms.push(format!("||{}^", c));
        }
        for f in forms {
            let dom = f[2..f.len() - 1].to_string();
            self.parsed
                .domain_sources
                .entry(dom.clone())
                .or_default()
                .insert(source.to_string());
            if self.seen.contains(&f) {
                self.parsed.stats.add("重复行", 1);
                continue;
            }
            self.seen.insert(f.clone());
            self.parsed.stats.add(tag, 1);
            self.parsed.net.push(Rule {
                kind: Kind::Net,
                domain: dom,
                mods: Vec::new(),
                raw: f,
                source: source.to_string(),
            });
        }
        true
    }
}
