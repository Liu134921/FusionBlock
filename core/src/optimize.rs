//! 等价化简：只做删除判定。语义与 fusionblock/optimize.py 一致，顺序不能改。

use crate::rules::{Kind, Parsed, Rule};
use std::collections::{HashMap, HashSet};

pub const DANGER: [&str; 7] = ["xyz", "click", "cfd", "today", "*", "[::]", "[::ffff:b2a2:ecde]"];
pub const ROOT_GUARD_WHY: &str = "淘宝/天猫图片与静态资源 CDN，整域拦会让商品图全挂";
pub const ROOT_GUARD: &str = "alicdn.com";
pub const EXCLUDE: [&str; 5] = [
    "||wxs.qq.com^",
    "||wximg.wxs.qq.com^",
    "||badjs.weixinbridge.com^",
    "||minorshort.weixin.qq.com^",
    "||szlong.weixin.qq.com^",
];
pub const WX_ROOT: &str = "wxs.qq.com";
pub const MERGE_THRESHOLD: usize = 8;

fn scoped(r: &Rule) -> bool {
    r.has_prefix("domain=") || r.has_prefix("app=")
}

fn wechat(r: &Rule) -> bool {
    EXCLUDE.contains(&&*r.raw)
        || r.domain == WX_ROOT
        || r.domain.ends_with(".wxs.qq.com")
}

fn hit_suffix(domain: &str, table: &HashSet<String>) -> Option<String> {
    let mut s = domain;
    loop {
        if table.contains(s) {
            return Some(s.to_string());
        }
        match s.find('.') {
            Some(i) => s = &s[i + 1..],
            None => return None,
        }
    }
}

fn hit_parent(domain: &str, table: &HashSet<String>) -> Option<String> {
    match domain.find('.') {
        Some(i) => hit_suffix(&domain[i + 1..], table),
        None => None,
    }
}

fn static_reason(r: &Rule, exset: &HashSet<String>) -> Option<(String, String)> {
    let d = r.domain.as_str();
    if DANGER.contains(&d) && !scoped(r) {
        return Some(("危险宽泛".into(), r.raw.to_string()));
    }
    if d == ROOT_GUARD && r.is_global_domain() && !scoped(r) {
        return Some(("父域保护".into(), format!("{}   <-{}", r.raw, ROOT_GUARD_WHY)));
    }
    if wechat(r) {
        return Some(("微信保护".into(), r.raw.to_string()));
    }
    if !r.has("important") {
        if let Some(hit) = hit_suffix(d, exset) {
            return Some(("例外覆盖".into(), format!("{}   <-被 @@||{}^ 豁免", r.raw, hit)));
        }
    }
    None
}

// 路径规则只有这些纯拦截修饰符时，被同域整域拦截覆盖才是真冗余。
// redirect / removeparam / replace / csp / header 等会改变响应或 URL，不能删。
const PATH_BLOCK_MODS: [&str; 42] = [
    "all", "script", "image", "stylesheet", "xmlhttprequest", "xhr", "subdocument",
    "frame", "document", "doc", "css", "font", "media", "mp4", "other", "object",
    "ping", "popup", "third-party", "first-party", "3p", "1p",
    "~script", "~image", "~stylesheet", "~xmlhttprequest", "~xhr", "~subdocument",
    "~frame", "~document", "~doc", "~css", "~font", "~media", "~mp4", "~other",
    "~object", "~ping", "~third-party", "~first-party", "~3p", "~1p",
];

fn path_block_only(r: &Rule) -> bool {
    for m in &r.mods {
        let low = m.to_ascii_lowercase();
        if PATH_BLOCK_MODS.contains(&low.as_str()) {
            continue;
        }
        if low.starts_with("domain=") || low.starts_with("app=") {
            continue;
        }
        return false;
    }
    true
}

fn covered_reason(r: &Rule, cov: &HashSet<String>) -> Option<(String, String)> {
    if r.kind == Kind::Net && !r.mods.is_empty() && cov.contains(&r.domain) {
        return Some(("修饰符冗余".into(), format!("{}   <-已由 ||{}^ 覆盖", r.raw, r.domain)));
    }
    if r.kind == Kind::Path && cov.contains(&r.domain) && path_block_only(r) {
        return Some(("路径冗余".into(), format!("{}   <-已由 ||{}^ 整域覆盖", r.raw, r.domain)));
    }
    if let Some(hit) = hit_parent(&r.domain, cov) {
        return Some(("祖先覆盖".into(), format!("{}   <-已由 ||{}^ 覆盖", r.raw, hit)));
    }
    None
}

pub struct OptResult {
    pub kept: Vec<usize>,
    pub stats: Vec<(String, i64)>,
    pub samples: Vec<(String, Vec<String>)>,
    pub merge: Vec<(String, usize)>,
}

pub fn optimize(parsed: &Parsed) -> OptResult {
    let net = &parsed.net;
    let exset: HashSet<String> = parsed
        .exc
        .iter()
        .filter(|r| r.kind == Kind::Exc && r.mods.is_empty())
        .map(|r| r.domain.clone())
        .collect();

    let timing = std::env::var("FB_TIMING").is_ok();
    let t0 = std::time::Instant::now();
    let mut judged: Vec<(Option<(String, String)>, usize)> = Vec::with_capacity(net.len());
    for (i, r) in net.iter().enumerate() {
        judged.push((static_reason(r, &exset), i));
    }
    if timing {
        eprintln!("[t]   static pass {:.2}s", t0.elapsed().as_secs_f64());
    }

    let mut alive: Vec<usize> = judged
        .iter()
        .filter(|(why, _)| why.is_none())
        .map(|(_, i)| *i)
        .collect();

    let mut rounds = 0usize;
    let t1 = std::time::Instant::now();
    loop {
        rounds += 1;
        let cov: HashSet<String> = alive
            .iter()
            .filter(|i| net[**i].is_global_domain())
            .map(|i| net[*i].domain.clone())
            .collect();
        let kept: Vec<usize> = alive
            .iter()
            .copied()
            .filter(|i| covered_reason(&net[*i], &cov).is_none())
            .collect();
        if kept.len() == alive.len() {
            break;
        }
        alive = kept;
    }

    if timing {
        eprintln!("[t]   cover loop {} rounds {:.2}s", rounds, t1.elapsed().as_secs_f64());
    }
    let cov: HashSet<String> = alive
        .iter()
        .filter(|i| net[**i].is_global_domain())
        .map(|i| net[*i].domain.clone())
        .collect();

    let mut order: Vec<String> = Vec::new();
    let mut counts: Vec<i64> = Vec::new();
    let mut samples: Vec<(String, Vec<String>)> = Vec::new();
    for (why, i) in judged.iter() {
        let hit = match why {
            Some(w) => Some(w.clone()),
            None => covered_reason(&net[*i], &cov),
        };
        let (key, detail) = match hit {
            Some(x) => x,
            None => continue,
        };
        let idx = match order.iter().position(|k| *k == key) {
            Some(pos) => {
                counts[pos] += 1;
                pos
            }
            None => {
                order.push(key.clone());
                counts.push(1);
                samples.push((key.clone(), Vec::new()));
                order.len() - 1
            }
        };
        if samples[idx].1.len() < 6 {
            samples[idx].1.push(detail);
        }
    }

    let mut stats: Vec<(String, i64)> = order.into_iter().zip(counts).collect();
    stats.sort_by(|a, b| b.1.cmp(&a.1));

    OptResult {
        kept: alive,
        stats,
        samples,
        merge: merge_candidates(net),
    }
}

pub fn merge_candidates(net: &[Rule]) -> Vec<(String, usize)> {
    // 用哈希计数；按首次出现的顺序保留，方便报告稳定
    let mut order: Vec<String> = Vec::new();
    let mut counts: HashMap<String, usize> = HashMap::new();
    for r in net {
        if !r.mods.is_empty() || r.kind != Kind::Net {
            continue;
        }
        if let Some(i) = r.domain.find('.') {
            let parent = &r.domain[i + 1..];
            if parent.contains('.') {
                match counts.get_mut(parent) {
                    Some(c) => *c += 1,
                    None => {
                        order.push(parent.to_string());
                        counts.insert(parent.to_string(), 1);
                    }
                }
            }
        }
    }
    let mut cand: Vec<(String, usize)> = order
        .into_iter()
        .filter_map(|k| counts.get(&k).map(|n| (k.clone(), *n)))
        .filter(|(_, n)| *n >= MERGE_THRESHOLD)
        .collect();
    cand.sort_by(|a, b| b.1.cmp(&a.1));
    cand
}
