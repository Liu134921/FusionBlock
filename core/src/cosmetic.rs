//! 元素隐藏规则归并：同一选择器散落在多个域上时合并成一行。

use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::sync::OnceLock;

const MAX_DOMAINS: usize = 40;

fn split_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^([^#]+?)(#@?[$?%]*#)(.+)$").unwrap())
}

pub struct MergeStats {
    pub input: usize,
    pub merged_groups: usize,
    pub saved: usize,
    pub out: usize,
}

pub fn merge_cosmetic(lines: &[String]) -> (Vec<String>, MergeStats) {
    let mut groups: HashMap<(String, String), HashSet<String>> = HashMap::new();
    let mut passthrough: Vec<String> = Vec::new();

    for line in lines {
        let s = line.trim();
        let caps = match split_re().captures(s) {
            Some(c) => c,
            None => {
                passthrough.push(s.to_string());
                continue;
            }
        };
        let left = caps.get(1).map(|m| m.as_str()).unwrap_or("");
        let sep = caps.get(2).map(|m| m.as_str()).unwrap_or("");
        let right = caps.get(3).map(|m| m.as_str()).unwrap_or("");
        let mut domains: Vec<String> = left
            .split(',')
            .map(|d| d.trim())
            .filter(|d| !d.is_empty())
            .map(|d| d.to_string())
            .collect();
        if domains.is_empty() || domains.iter().any(|d| d.starts_with('~')) || right.is_empty() {
            passthrough.push(s.to_string());
            continue;
        }
        let entry = groups
            .entry((sep.to_string(), right.to_string()))
            .or_default();
        domains.drain(..).for_each(|d| {
            entry.insert(d.to_lowercase());
        });
    }

    let mut out: Vec<String> = Vec::new();
    let mut merged_groups = 0usize;
    let keys: Vec<(String, String)> = groups.keys().cloned().collect();
    for key in keys {
        let doms = &groups[&key];
        let mut ordered: Vec<String> = doms.iter().cloned().collect();
        ordered.sort();
        if ordered.len() > 1 {
            merged_groups += 1;
        }
        for chunk in ordered.chunks(MAX_DOMAINS) {
            out.push(format!("{}{}{}", chunk.join(","), key.0, key.1));
        }
    }

    let input = lines.len();
    out.extend(passthrough);
    out.sort();
    out.dedup();
    let n = out.len();
    (
        out,
        MergeStats {
            input,
            merged_groups,
            saved: input.saturating_sub(n),
            out: n,
        },
    )
}
