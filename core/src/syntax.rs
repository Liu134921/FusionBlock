//! AdGuard 规则的语法校验。
//!
//! 按 @adguard/agtree 的语法定义自己实现一遍：网络规则的图案与修饰符、
//! 元素隐藏标记、脚本注入、`$$` 的 HTML 过滤，逐行判。
//!
//! 结果分两级：错误（AdGuard 根本解析不了，规则等于废纸）和警告
//! （能解析但 AdGuard 不认这个修饰符，等于不生效）。只有错误会让校验失败。

use regex::Regex;
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::sync::OnceLock;

struct Mod {
    name: &'static str,
    assignable: bool,
    negatable: bool,
    value_optional: bool,
}

const MODS: [Mod; 66] = [
Mod { name: "1p", assignable: false, negatable: false, value_optional: false },
    Mod { name: "3p", assignable: false, negatable: true, value_optional: false },
    Mod { name: "_", assignable: false, negatable: false, value_optional: false },
    Mod { name: "all", assignable: false, negatable: false, value_optional: false },
    Mod { name: "app", assignable: true, negatable: false, value_optional: false },
    Mod { name: "badfilter", assignable: false, negatable: false, value_optional: false },
    Mod { name: "content", assignable: false, negatable: false, value_optional: false },
    Mod { name: "cookie", assignable: true, negatable: false, value_optional: true },
    Mod { name: "csp", assignable: true, negatable: false, value_optional: true },
    Mod { name: "css", assignable: false, negatable: true, value_optional: false },
    Mod { name: "denyallow", assignable: true, negatable: false, value_optional: false },
    Mod { name: "doc", assignable: false, negatable: false, value_optional: false },
    Mod { name: "document", assignable: false, negatable: false, value_optional: false },
    Mod { name: "domain", assignable: true, negatable: false, value_optional: false },
    Mod { name: "ehide", assignable: false, negatable: false, value_optional: false },
    Mod { name: "elemhide", assignable: false, negatable: false, value_optional: false },
    Mod { name: "empty", assignable: false, negatable: false, value_optional: false },
    Mod { name: "extension", assignable: false, negatable: true, value_optional: false },
    Mod { name: "first-party", assignable: false, negatable: false, value_optional: false },
    Mod { name: "font", assignable: false, negatable: true, value_optional: false },
    Mod { name: "frame", assignable: false, negatable: true, value_optional: false },
    Mod { name: "from", assignable: true, negatable: false, value_optional: false },
    Mod { name: "genericblock", assignable: false, negatable: false, value_optional: false },
    Mod { name: "generichide", assignable: false, negatable: false, value_optional: false },
    Mod { name: "ghide", assignable: false, negatable: false, value_optional: false },
    Mod { name: "header", assignable: true, negatable: true, value_optional: false },
    Mod { name: "hls", assignable: true, negatable: false, value_optional: true },
    Mod { name: "image", assignable: false, negatable: true, value_optional: false },
    Mod { name: "important", assignable: false, negatable: false, value_optional: false },
    Mod { name: "inline-font", assignable: false, negatable: true, value_optional: false },
    Mod { name: "inline-script", assignable: false, negatable: true, value_optional: false },
    Mod { name: "jsinject", assignable: false, negatable: false, value_optional: false },
    Mod { name: "jsonprune", assignable: true, negatable: false, value_optional: true },
    Mod { name: "match-case", assignable: false, negatable: true, value_optional: false },
    Mod { name: "media", assignable: false, negatable: true, value_optional: false },
    Mod { name: "method", assignable: true, negatable: false, value_optional: false },
    Mod { name: "mp4", assignable: false, negatable: false, value_optional: false },
    Mod { name: "network", assignable: false, negatable: false, value_optional: false },
    Mod { name: "object", assignable: false, negatable: true, value_optional: false },
    Mod { name: "object-subrequest", assignable: false, negatable: true, value_optional: false },
    Mod { name: "other", assignable: false, negatable: true, value_optional: false },
    Mod { name: "permissions", assignable: true, negatable: false, value_optional: true },
    Mod { name: "ping", assignable: false, negatable: true, value_optional: false },
    Mod { name: "popup", assignable: false, negatable: false, value_optional: false },
    Mod { name: "redirect", assignable: true, negatable: false, value_optional: true },
    Mod { name: "redirect-rule", assignable: true, negatable: false, value_optional: true },
    Mod { name: "referrerpolicy", assignable: true, negatable: false, value_optional: true },
    Mod { name: "removeheader", assignable: true, negatable: false, value_optional: true },
    Mod { name: "removeparam", assignable: true, negatable: false, value_optional: true },
    Mod { name: "replace", assignable: true, negatable: false, value_optional: true },
    Mod { name: "rewrite", assignable: true, negatable: false, value_optional: true },
    Mod { name: "script", assignable: false, negatable: true, value_optional: false },
    Mod { name: "shide", assignable: false, negatable: false, value_optional: false },
    Mod { name: "specifichide", assignable: false, negatable: false, value_optional: false },
    Mod { name: "stealth", assignable: true, negatable: false, value_optional: true },
    Mod { name: "stylesheet", assignable: false, negatable: true, value_optional: false },
    Mod { name: "subdocument", assignable: false, negatable: true, value_optional: false },
    Mod { name: "third-party", assignable: false, negatable: true, value_optional: false },
    Mod { name: "to", assignable: true, negatable: false, value_optional: false },
    Mod { name: "urlblock", assignable: false, negatable: false, value_optional: false },
    Mod { name: "urltransform", assignable: true, negatable: false, value_optional: true },
    Mod { name: "webrtc", assignable: false, negatable: true, value_optional: false },
    Mod { name: "websocket", assignable: false, negatable: true, value_optional: false },
    Mod { name: "xhr", assignable: false, negatable: true, value_optional: false },
    Mod { name: "xmlhttprequest", assignable: false, negatable: true, value_optional: false },
    Mod { name: "~third-party", assignable: false, negatable: false, value_optional: false },
];


/// 元素隐藏标记，长的排前面
const MARKERS: [&str; 8] = ["#@?#", "#@$#", "#@%#", "#@#", "#?#", "#$#", "#%#", "##"];

#[derive(Clone, Copy, PartialEq)]
enum Sev {
    Error,
    Warn,
}

pub struct Problem {
    pub line: usize,
    pub sev: Sev,
    pub what: String,
}

pub struct Report {
    pub file: String,
    pub total: usize,
    pub problems: Vec<Problem>,
}

impl Report {
    pub fn errors(&self) -> usize {
        self.problems.iter().filter(|p| p.sev == Sev::Error).count()
    }
}

type R = Result<(), (Sev, String)>;

fn err(msg: String) -> R {
    Err((Sev::Error, msg))
}

fn warn(msg: String) -> R {
    Err((Sev::Warn, msg))
}

fn find_mod(name: &str) -> Option<&'static Mod> {
    MODS.iter().find(|m| m.name == name)
}

fn scriptlet_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^//scriptlet\('(?:[^'\\]|\\.)*'(?:, '(?:[^'\\]|\\.)*')*\)$").unwrap())
}

fn scriptlet_name(l: &str) -> Option<&str> {
    let rest = l.strip_prefix("//scriptlet('")?;
    rest.find('\'').map(|i| &rest[..i])
}

pub fn check_paths(paths: &[String]) -> (Vec<Report>, usize) {
    let mut reports = Vec::new();
    let mut errors = 0;
    for p in paths {
        match fs::read_to_string(p) {
            Ok(text) => {
                let r = check_text(&text, p);
                errors += r.errors();
                reports.push(r);
            }
            Err(e) => {
                eprintln!("{}: {}", p, e);
                errors += 1;
            }
        }
    }
    (reports, errors)
}

pub fn check_text(text: &str, file: &str) -> Report {
    let mut rep = Report {
        file: file.to_string(),
        total: 0,
        problems: Vec::new(),
    };
    for (i, raw) in text.lines().enumerate() {
        let l = raw.trim();
        if l.is_empty() || l.starts_with('!') {
            continue;
        }
        if l.starts_with('[') && l.ends_with(']') {
            continue;
        }
        rep.total += 1;
        match check_line(l) {
            Ok(()) => {}
            Err((sev, what)) => rep.problems.push(Problem {
                line: i + 1,
                sev,
                what: format!("{} | {}", what, l),
            }),
        }
    }
    rep
}

pub fn check_line(l: &str) -> R {
    let body = l.strip_prefix("@@").unwrap_or(l);
    if body.is_empty() {
        return err("空规则".to_string());
    }
    if let Some(pos) = cosmetic_pos(body) {
        let (domains, rest) = body.split_at(pos);
        return check_cosmetic(domains, rest);
    }
    if let Some(pos) = body.find("$$") {
        return check_html(&body[..pos], &body[pos + 2..]);
    }
    check_network(body)
}

/// 元素隐藏标记的位置；修饰符里的 `#` 不算标记
fn cosmetic_pos(body: &str) -> Option<usize> {
    let start = regex_end(body);
    let dollar = body
        .char_indices()
        .find(|(i, c)| *i >= start && *c == '$')
        .map(|(i, _)| i);
    for i in 0..body.len() {
        if body.as_bytes()[i] != b'#' {
            continue;
        }
        if let Some(d) = dollar {
            if i > d {
                return None;
            }
        }
        let rest = &body[i..];
        if MARKERS.iter().any(|m| rest.starts_with(m)) {
            return Some(i);
        }
    }
    None
}

fn valid_domains(s: &str) -> R {
    for d in s.split(',') {
        let d = d.trim();
        if d.is_empty() {
            return err("域名列表有空项".to_string());
        }
        if d.chars().any(|c| c.is_whitespace() || c == '#') {
            return err(format!("域名不合法: {}", d));
        }
    }
    Ok(())
}

fn check_cosmetic(domains: &str, rest: &str) -> R {
    let marker = match MARKERS.iter().find(|m| rest.starts_with(**m)) {
        Some(m) => *m,
        None => return err("认不出元素隐藏标记".to_string()),
    };
    let body = &rest[marker.len()..];
    if body.trim().is_empty() {
        return err("元素隐藏缺内容".to_string());
    }
    if !domains.is_empty() {
        valid_domains(domains)?;
    }
    match marker {
        "#%#" | "#@%#" => {
            // `#%#<js>` 是 AdGuard 的旧写法，照样能用，只有 //scriptlet 才查过程名
            let name = match scriptlet_name(body) {
                Some(n) => n,
                None => return Ok(()),
            };
            if !scriptlet_re().is_match(body) {
                return err("scriptlet 参数不合法".to_string());
            }
            let bare = name.strip_prefix("ubo-").unwrap_or(name);
            if !crate::rules::adg_scriptlet(bare) {
                return warn(format!("AdGuard 没有过程 {}", bare));
            }
        }
        "#$#" | "#@$#" => {
            if !body.contains('{') || !body.contains('}') {
                return err("CSS 注入缺声明块".to_string());
            }
        }
        _ => {
            if body.starts_with('^') {
                return err("uBO 的 ##^ 过滤写法 AdGuard 不认".to_string());
            }
            if body.starts_with("+js(") {
                return err("uBO 的 +js 写法 AdGuard 不认".to_string());
            }
        }
    }
    Ok(())
}

fn check_html(domains: &str, rest: &str) -> R {
    if !domains.is_empty() {
        valid_domains(domains)?;
    }
    let first = match rest.chars().next() {
        Some(c) => c,
        None => return err("$$ 后面为空".to_string()),
    };
    if !first.is_ascii_alphabetic() || !rest.contains('[') || !rest.ends_with(']') {
        return warn("$$ 要写成 tag[属性=\"值\"]".to_string());
    }
    Ok(())
}

fn split_mods(s: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    let mut in_re = false;
    let mut esc = false;
    for ch in s.chars() {
        if esc {
            cur.push(ch);
            esc = false;
            continue;
        }
        match ch {
            '\\' => {
                cur.push(ch);
                esc = true;
            }
            '/' => {
                in_re = !in_re;
                cur.push(ch);
            }
            ',' if !in_re => out.push(std::mem::take(&mut cur)),
            _ => cur.push(ch),
        }
    }
    out.push(cur);
    out
}

fn validate_mod(tok: &str) -> R {
    let t = tok.trim();
    if t.is_empty() {
        return err("空修饰符".to_string());
    }
    let (negated, rest) = match t.strip_prefix('~') {
        Some(r) => (true, r),
        None => (false, t),
    };
    if rest.is_empty() {
        return err("只有 ~ 没有名字".to_string());
    }
    let (name, value) = match rest.split_once('=') {
        Some((n, v)) => (n, Some(v)),
        None => (rest, None),
    };
    let m = match find_mod(name) {
        Some(m) => m,
        None => return warn(format!("AdGuard 没有 ${}", name)),
    };
    match value {
        Some(v) => {
            if v.is_empty() {
                return err(format!("${} 缺值", name));
            }
            if !m.assignable {
                return warn(format!("${} 不该带值", name));
            }
        }
        None => {
            if m.assignable && !m.value_optional {
                return warn(format!("${} 缺参数", name));
            }
        }
    }
    if negated && !m.negatable {
        return warn(format!("${} 不能取反", name));
    }
    Ok(())
}

/// 规则开头的 `/.../` 是正则图案，里面的 `$` 不算修饰符起点
fn regex_end(body: &str) -> usize {
    if !body.starts_with('/') {
        return 0;
    }
    let bytes = body.as_bytes();
    let mut esc = false;
    for i in 1..bytes.len() {
        if esc {
            esc = false;
            continue;
        }
        match bytes[i] {
            b'\\' => esc = true,
            b'/' => return i + 1,
            _ => {}
        }
    }
    0
}

fn check_network(body: &str) -> R {
    let start = regex_end(body);
    let mut dollar = None;
    for (i, ch) in body.char_indices() {
        if i < start {
            continue;
        }
        if ch == '$' {
            dollar = Some(i);
            break;
        }
    }
    let (pattern, mods) = match dollar {
        Some(i) => (&body[..i], Some(&body[i + 1..])),
        None => (body, None),
    };
    if pattern.is_empty() {
        return warn("图案为空".to_string());
    }
    if pattern.contains(' ') || pattern.contains('\t') {
        return err("图案里有空格".to_string());
    }
    if let Some(m) = mods {
        if m.is_empty() {
            return err("$ 后面没有修饰符".to_string());
        }
        let mut first_warn: Option<(Sev, String)> = None;
        let mut has_err = None;
        for tok in split_mods(m) {
            if let Err((sev, msg)) = validate_mod(&tok) {
                match sev {
                    Sev::Error => {
                        if has_err.is_none() {
                            has_err = Some(msg);
                        }
                    }
                    Sev::Warn => {
                        if first_warn.is_none() {
                            first_warn = Some((Sev::Warn, msg));
                        }
                    }
                }
            }
        }
        if let Some(msg) = has_err {
            return Err((Sev::Error, msg));
        }
        if let Some(w) = first_warn {
            return Err(w);
        }
    }
    Ok(())
}

pub fn run(paths: &[String]) -> i32 {
    let (reports, errors) = check_paths(paths);
    let mut reasons: BTreeMap<(u8, String), usize> = BTreeMap::new();
    let mut warns = 0;
    for r in &reports {
        println!(
            "{}: {} 条，错误 {}，警告 {}",
            r.file,
            r.total,
            r.errors(),
            r.problems.len() - r.errors()
        );
        let mut shown: Vec<&Problem> = r.problems.iter().filter(|p| p.sev == Sev::Error).collect();
        shown.extend(r.problems.iter().filter(|p| p.sev == Sev::Warn));
        for p in shown.into_iter().take(10) {
            let tag = if p.sev == Sev::Error { "错误" } else { "警告" };
            eprintln!("  {}:{} [{}] {}", r.file, p.line, tag, p.what);
        }
        for p in &r.problems {
            let k = (if p.sev == Sev::Error { 0 } else { 1 }, p.what.split(" | ").next().unwrap_or("").to_string());
            *reasons.entry(k).or_insert(0) += 1;
        }
        warns += r.problems.len() - r.errors();
    }
    if !reasons.is_empty() {
        let mut top: Vec<_> = reasons.into_iter().collect();
        top.sort_by(|a, b| b.1.cmp(&a.1));
        for ((sev, reason), n) in top.iter().take(10) {
            eprintln!("  {} 条{}：{}", n, if *sev == 0 { "错误" } else { "警告" }, reason);
        }
    }
    if errors > 0 {
        eprintln!("语法错误 {} 条，警告 {} 条", errors, warns);
        1
    } else {
        println!("语法错误 0，警告 {} 条", warns);
        0
    }
}
