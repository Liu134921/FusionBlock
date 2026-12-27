//! AdGuard `$to` 批量合并纯域名规则；与 fusionblock/compress.py 保持逐字节一致。

use crate::rules::{Kind, Parsed, Rule};
use regex::Regex;
use std::collections::{BTreeMap, BTreeSet, HashSet};
use std::sync::OnceLock;

const MAXLEN: usize = 8000;
const BAD_SUFFIX_TOKENS: [&str; 18] = [
    "denyallow=", "to=", "badfilter", "domain=", "app=", "replace=", "cookie=",
    "removeparam", "csp=", "header=", "method=", "client=", "ctag=", "dnsrewrite",
    "redirect=", "referrerpolicy", "permissions=", "urltransform",
];

fn badfilter_net_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\|\|([^\^/$|]+)\^\$badfilter$").unwrap())
}
fn badfilter_exc_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^@@\|\|([^\^/$|]+)\^\$badfilter$").unwrap())
}
fn pure_exc_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^@@\|\|([^\^/$|]+)\^(\$[^\s]*)?$").unwrap())
}

fn norm_host(s: &str) -> String {
    s.trim_end_matches('.').to_ascii_lowercase()
}

pub fn is_batchable_domain(domain: &str) -> bool {
    if domain.is_empty() || domain.len() > 253 || !domain.contains('.') {
        return false;
    }
    let labels: Vec<&str> = domain.split('.').collect();
    if labels.len() < 2 {
        return false;
    }
    let mut has_alpha = false;
    for lab in labels {
        if lab.is_empty() || lab.len() > 63 {
            return false;
        }
        let bytes = lab.as_bytes();
        if !bytes[0].is_ascii_alphanumeric() || !bytes[bytes.len() - 1].is_ascii_alphanumeric() {
            return false;
        }
        for &b in bytes {
            if !(b.is_ascii_alphanumeric() || b == b'-') {
                return false;
            }
            if b.is_ascii_lowercase() {
                has_alpha = true;
            }
        }
    }
    has_alpha
}

fn pack_lines<F: Fn(&str) -> String>(
    domains: &[String],
    prefix: &str,
    suffix: &str,
    original: F,
) -> Vec<String> {
    let set: BTreeSet<String> = domains.iter().cloned().collect();
    let mut lines: Vec<String> = Vec::new();
    let mut cur: Vec<String> = Vec::new();
    let mut cur_len = prefix.len() + suffix.len();
    for item in set {
        let add = item.len() + if cur.is_empty() { 0 } else { 1 };
        if !cur.is_empty() && cur_len + add > MAXLEN {
            if cur.len() == 1 {
                lines.push(original(&cur[0]));
            } else {
                lines.push(format!("{}{}{}", prefix, cur.join("|"), suffix));
            }
            cur.clear();
            cur_len = prefix.len() + suffix.len();
        }
        cur.push(item);
        cur_len += cur.last().map(|s| s.len()).unwrap_or(0)
            + if cur.len() > 1 { 1 } else { 0 };
    }
    if !cur.is_empty() {
        if cur.len() == 1 {
            lines.push(original(&cur[0]));
        } else {
            lines.push(format!("{}{}{}", prefix, cur.join("|"), suffix));
        }
    }
    lines
}

fn badfilter_domains(parsed: &Parsed) -> (HashSet<String>, HashSet<String>) {
    let mut bad_net: HashSet<String> = HashSet::new();
    let mut bad_exc: HashSet<String> = HashSet::new();
    for r in parsed.net.iter().chain(parsed.exc.iter()) {
        let raw: &str = &r.raw;
        if let Some(c) = badfilter_net_re().captures(raw) {
            bad_net.insert(norm_host(&c[1]));
        }
        if let Some(c) = badfilter_exc_re().captures(raw) {
            bad_exc.insert(norm_host(&c[1]));
        }
    }
    for raw in parsed.raw.iter() {
        let raw: &str = raw;
        if let Some(c) = badfilter_net_re().captures(raw) {
            bad_net.insert(norm_host(&c[1]));
        }
        if let Some(c) = badfilter_exc_re().captures(raw) {
            bad_exc.insert(norm_host(&c[1]));
        }
    }
    (bad_net, bad_exc)
}

pub fn compress_network_lines(parsed: &Parsed, kept: &[usize]) -> Vec<String> {
    let (bad_net, _) = badfilter_domains(parsed);
    let mut batched: Vec<String> = Vec::new();
    let mut out: Vec<String> = Vec::new();
    for &i in kept {
        let rule: &Rule = &parsed.net[i];
        let exact = format!("||{}^", rule.domain);
        if rule.kind == Kind::Net
            && rule.mods.is_empty()
            && rule.raw.as_ref() == exact
            && !bad_net.contains(&rule.domain)
            && is_batchable_domain(&rule.domain)
        {
            batched.push(rule.domain.clone());
        } else {
            out.push(rule.raw.to_string());
        }
    }
    out.extend(pack_lines(&batched, "*$to=", "", |d| format!("||{}^", d)));
    out.sort();
    out.dedup();
    out
}

pub fn compress_exception_lines(parsed: &Parsed) -> Vec<String> {
    let (_, bad_exc) = badfilter_domains(parsed);
    let mut groups: BTreeMap<String, Vec<String>> = BTreeMap::new();
    let mut out: Vec<String> = Vec::new();
    for rule in &parsed.exc {
        let raw: &str = &rule.raw;
        let caps = match pure_exc_re().captures(raw) {
            Some(c) => c,
            None => {
                out.push(raw.to_string());
                continue;
            }
        };
        let domain = caps.get(1).map(|m| m.as_str()).unwrap_or("");
        let suffix = caps.get(2).map(|m| m.as_str()).unwrap_or("");
        if domain != norm_host(domain)
            || domain != rule.domain
            || !is_batchable_domain(domain)
            || bad_exc.contains(domain)
            || BAD_SUFFIX_TOKENS
                .iter()
                .any(|x| suffix.contains(x))
        {
            out.push(raw.to_string());
            continue;
        }
        groups.entry(suffix.to_string()).or_default().push(domain.to_string());
    }
    for (suffix, domains) in groups {
        let mods = suffix.strip_prefix('$').unwrap_or(&suffix);
        let sfx = if mods.is_empty() {
            String::new()
        } else {
            format!(",{}", mods)
        };
        let s_for_orig = suffix.clone();
        out.extend(pack_lines(&domains, "@@*$to=", &sfx, move |d| {
            format!("@@||{}^", d) + &s_for_orig
        }));
    }
    out.sort();
    out.dedup();
    out
}

/// 产物里的实际有效规则数：把 `*$to=` / `@@*$to=` 批量行展开成域名条数。
/// 只统计非注释行；普通规则一行算一条。
pub fn effective_rule_count(text: &str) -> usize {
    let mut total = 0usize;
    for raw in text.lines() {
        let line = raw.trim();
        if line.is_empty() || line.starts_with('!') {
            continue;
        }
        if let Some(rest) = line.strip_prefix("*$to=") {
            total += rest.split('|').filter(|x| !x.is_empty()).count();
        } else if let Some(rest) = line.strip_prefix("@@*$to=") {
            let domains = rest.split(',').next().unwrap_or("");
            total += domains.split('|').filter(|x| !x.is_empty()).count();
        } else {
            total += 1;
        }
    }
    total
}

#[cfg(test)]
mod tests {
    use super::effective_rule_count;

    #[test]
    fn counts_expanded_to_rules() {
        let text = "! comment\n*$to=a.com|b.com|c.com\n@@*$to=x.com|y.com,generichide\n||plain.com^\n##.ad\n";
        assert_eq!(effective_rule_count(text), 7);
    }
}
