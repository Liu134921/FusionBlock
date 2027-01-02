//! 元素隐藏规则归并：同一选择器跨域合并、同批域选择器合并、通用简单选择器合并。
//! 语义与 fusionblock/cosmetic.py 保持逐字节一致。

use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::sync::OnceLock;

const MAX_DOMAINS: usize = 40;
const MAXLEN: usize = 8000;

const EXT_PSEUDO: [&str; 20] = [
    ":style(", ":contains(", ":has-text(", ":xpath(", ":matches-css", ":upward(",
    ":remove", ":watch-attr", ":min-text-length", ":others", ":if(", ":if-not(",
    ":matches-attr", ":matches-property", ":nth-ancestor", ":matches-path(",
    ":-abp-", ":matches-media", ":matches-descendants", "+js(",
];

fn split_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^([^#]*?)(#@?[$?%]*#)(.+)$").unwrap())
}

fn simple_generic_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^(?:[A-Za-z][A-Za-z0-9_-]*)?(?:[.#][A-Za-z0-9_-]+)+$").unwrap())
}

pub struct MergeStats {
    pub input: usize,
    pub merged_groups: usize,
    pub saved: usize,
    pub out: usize,
}

fn safe_selector(sep: &str, right: &str) -> bool {
    if sep != "##" && sep != "#@#" {
        return false;
    }
    if right.is_empty() || right.starts_with('+') || right.starts_with('^') {
        return false;
    }
    if right.contains('{') || right.contains('}') {
        return false;
    }
    !EXT_PSEUDO.iter().any(|x| right.contains(x))
}

pub fn merge_cosmetic(lines: &[String]) -> (Vec<String>, MergeStats) {
    let mut per_selector: HashMap<(String, String), HashSet<String>> = HashMap::new();
    let mut generic_lines: Vec<(String, String)> = Vec::new();
    let mut passthrough: Vec<String> = Vec::new();
    let mut except_selectors: HashSet<String> = HashSet::new();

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
        let domains: Vec<String> = left
            .split(',')
            .map(|d| d.trim())
            .filter(|d| !d.is_empty())
            .map(|d| d.to_string())
            .collect();
        if sep == "#@#" {
            except_selectors.insert(right.trim().to_string());
        }
        if domains.is_empty() {
            if sep == "##" && !right.is_empty() {
                generic_lines.push((s.to_string(), right.trim().to_string()));
            } else {
                passthrough.push(s.to_string());
            }
            continue;
        }
        if domains.iter().any(|d| d.starts_with('~')) || right.is_empty() {
            passthrough.push(s.to_string());
            continue;
        }
        let entry = per_selector
            .entry((sep.to_string(), right.to_string()))
            .or_default();
        for d in domains {
            entry.insert(d.to_lowercase());
        }
    }

    let generic_all: HashSet<String> = generic_lines.iter().map(|(_, r)| r.clone()).collect();
    let mut generic_mergeable: Vec<String> = generic_lines
        .iter()
        .filter(|(_, right)| {
            !except_selectors.contains(right) && simple_generic_re().is_match(right)
        })
        .map(|(_, right)| right.clone())
        .collect();
    generic_mergeable.sort();
    generic_mergeable.dedup();
    let mut unmerged_generic: Vec<String> = generic_lines
        .iter()
        .filter(|(_, right)| {
            except_selectors.contains(right) || !simple_generic_re().is_match(right)
        })
        .map(|(s, _)| s.clone())
        .collect();
    unmerged_generic.sort();
    unmerged_generic.dedup();

    let mut per_left: HashMap<(String, Vec<String>), HashSet<String>> = HashMap::new();
    let mut out: Vec<String> = passthrough;
    out.extend(unmerged_generic);
    let mut selector_groups = 0usize;
    let keys: Vec<(String, String)> = per_selector.keys().cloned().collect();
    for key in keys {
        let doms = &per_selector[&key];
        let right_s = key.1.trim();
        if key.0 == "##"
            && generic_all.contains(right_s)
            && !except_selectors.contains(right_s)
        {
            continue;
        }
        let mut ordered: Vec<String> = doms.iter().cloned().collect();
        ordered.sort();
        if ordered.len() > 1 {
            selector_groups += 1;
        }
        // #@# 例外保持单独选择器写法；任何在 #@# 里出现的正选择器也不能并入选择器列表，
        // 否则引擎按整条选择器匹配例外时会失效（实测 TSUrlFilter 如此）。
        let safe = key.0 == "##"
            && safe_selector(&key.0, &key.1)
            && !except_selectors.contains(right_s);
        for chunk in ordered.chunks(MAX_DOMAINS) {
            if safe {
                per_left
                    .entry((key.0.clone(), chunk.to_vec()))
                    .or_default()
                    .insert(key.1.clone());
            } else {
                out.push(format!("{}{}{}", chunk.join(","), key.0, key.1));
            }
        }
    }

    for ((sep, doms), rights) in per_left {
        let prefix = format!("{}{}", doms.join(","), sep);
        let mut ordered: Vec<String> = rights.into_iter().collect();
        ordered.sort();
        let mut cur: Vec<String> = Vec::new();
        let mut cur_len = prefix.chars().count();
        for right in ordered {
            let add = right.chars().count() + if cur.is_empty() { 0 } else { 2 };
            if !cur.is_empty() && cur_len + add > MAXLEN {
                out.push(format!("{}{}", prefix, cur.join(", ")));
                cur.clear();
                cur_len = prefix.chars().count();
            }
            let was_empty = cur.is_empty();
            cur.push(right);
            cur_len += cur.last().map(|s| s.chars().count()).unwrap_or(0)
                + if was_empty { 0 } else { 2 };
        }
        if !cur.is_empty() {
            out.push(format!("{}{}", prefix, cur.join(", ")));
        }
    }

    // 通用 ## 简单选择器按逗号列表合并，单行不超过 MAXLEN。
    let mut cur: Vec<String> = Vec::new();
    let mut cur_len = 2usize;
    for right in generic_mergeable {
        let add = right.chars().count() + if cur.is_empty() { 0 } else { 2 };
        if !cur.is_empty() && cur_len + add > MAXLEN {
            out.push(format!("##{}", cur.join(", ")));
            cur.clear();
            cur_len = 2;
        }
        let was_empty = cur.is_empty();
        cur_len += right.chars().count() + if was_empty { 0 } else { 2 };
        cur.push(right);
    }
    if !cur.is_empty() {
        out.push(format!("##{}", cur.join(", ")));
    }

    let input = lines.len();
    out.sort();
    out.dedup();
    let n = out.len();
    (
        out,
        MergeStats {
            input,
            merged_groups: selector_groups,
            saved: input.saturating_sub(n),
            out: n,
        },
    )
}
