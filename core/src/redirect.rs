//! 与 fusionblock/redirect.py 逐字节对齐：字节系 / B 站系拦截规则按请求类型改空资源重定向。

use crate::rules::{Kind, Parsed, Rule};
use std::collections::HashSet;
use std::rc::Rc;

const ECO_SUFFIXES: &[&str] = &[
    "bytedance.com", "bytedance.net", "bytedance.org", "bytedance.im",
    "bytedns.net", "bytednsdoc.com",
    "byteimg.com", "bytecdn.cn", "bytegoofy.com", "bytescm.com", "byteicdn.com",
    "byteoversea.com", "bytetos.com", "ibytedtos.com", "ibytecdn.cn", "ibytecdn.com",
    "pstatp.com", "ipstatp.com", "snssdk.com", "isnssdk.com", "sgsnssdk.com",
    "toutiao.com", "toutiaostatic.com", "toutiaoimg.com", "toutiaoapi.com", "toutiaoyule.com",
    "douyin.com", "douyincdn.com", "douyinstatic.com", "douyinvod.com", "douyinpic.com",
    "ixigua.com", "ixiguavideo.com", "zjcdn.com", "fqnovel.com",
    "amemv.com", "zijieapi.com",
    "pglstatp-toutiao.com", "pangolin-sdk-toutiao.com", "pangle.io",
    "pangolin-sdk-toutiao1.com", "pangolin-sdk-toutiao2.com",
    "pangolin-sdk-toutiao3.com", "pangolin-sdk-toutiao4.com",
    "pangolin-sdk-toutiao5.com", "pangolin-sdk-toutiao-b.com",
    "tiktokpangle.us", "tiktokpangle-cdn-us.com",
    "bilibili.com", "bilibili.cn", "bilivideo.com", "bilivideo.cn",
    "hdslb.com", "biliapi.com", "biliapi.net", "biliimg.com",
    "biliapp.com", "biliapp.net", "bilicdn.com", "biligame.com", "b23.tv",
];

const TYPE_REDIRECT: &[(&str, &str)] = &[
    ("media", "noopmp4-1s"),
    ("script", "noopjs"),
    ("stylesheet", "noopcss"),
    ("image", "1x1-transparent.gif"),
    ("subdocument", "noopframe"),
    ("xmlhttprequest", "noopjson"),
    ("font", "empty"),
    ("other", "empty"),
    ("ping", "empty"),
    ("document", "empty"),
];

const SKIP_TOKENS: &[&str] = &[
    "empty", "badfilter", "stealth", "elemhide", "generichide",
    "ghide", "specifichide", "jsinject", "urlblock", "content",
    "extension", "hls", "popup", "websocket",
];
const SKIP_PREFIXES: &[&str] = &[
    "removeparam", "removeheader", "cookie", "header=", "replace=",
    "urltransform=", "csp=", "jsonprune", "xmlprune", "permissions=",
    "referrerpolicy=", "redirect=", "redirect-rule=",
];

fn is_eco_domain(domain: &str) -> bool {
    let d = domain.trim_end_matches('.').to_ascii_lowercase();
    let mut candidates: Vec<String> = vec![d.clone()];
    if d.contains('*') {
        let w = d.replace('*', "");
        let w = w.trim_start_matches('.').to_string();
        if !w.is_empty() && w != d {
            candidates.push(w);
        }
    }
    candidates.iter().any(|c| {
        ECO_SUFFIXES.iter().any(|s| {
            c == *s || (c.len() > s.len() && c.ends_with(s) && c.as_bytes()[c.len() - s.len() - 1] == b'.')
        })
    })
}

fn alias_type(low: &str) -> Option<&'static str> {
    Some(match low {
        "media" | "mp4" => "media",
        "script" => "script",
        "stylesheet" => "stylesheet",
        "image" => "image",
        "subdocument" | "frame" => "subdocument",
        "xmlhttprequest" | "xhr" => "xmlhttprequest",
        "font" => "font",
        "other" | "object" => "other",
        "ping" => "ping",
        "document" | "doc" => "document",
        _ => return None,
    })
}

fn is_type_token(tok: &str) -> bool {
    let low = tok.to_ascii_lowercase();
    let low = low.strip_prefix('~').unwrap_or(&low);
    alias_type(low).is_some()
}

fn resource_for(typ: &str) -> &'static str {
    for (t, r) in TYPE_REDIRECT {
        if *t == typ {
            return r;
        }
    }
    "empty"
}

fn skip_tokens(tokens: &[String]) -> bool {
    tokens.iter().any(|tok| {
        let low = tok.to_ascii_lowercase();
        SKIP_TOKENS.iter().any(|s| low == *s)
            || SKIP_PREFIXES.iter().any(|p| low.starts_with(p))
    })
}

fn raw_parts(raw: &str, has_mods: bool) -> (String, Vec<String>) {
    let idx = match raw.rfind('$') {
        Some(i) if i > 0 && i + 1 < raw.len() => i,
        _ => return (raw.to_string(), Vec::new()),
    };
    let tail_s = &raw[idx + 1..];
    if !has_mods && !tail_s.contains('=') && !tail_s.contains('|') && !tail_s.contains('~') {
        return (raw.to_string(), Vec::new());
    }
    let mut tokens: Vec<String> = Vec::new();
    for tok in raw[idx + 1..].split(',') {
        if !tok.is_empty() && !tokens.iter().any(|x| x == tok) {
            tokens.push(tok.to_string());
        }
    }
    (raw[..idx].to_string(), tokens)
}

fn convert(rule: &Rule) -> Vec<Rule> {
    if !matches!(rule.kind, Kind::Net | Kind::Path) || !is_eco_domain(&rule.domain) {
        return vec![rule.clone()];
    }
    let (base, tokens) = raw_parts(&rule.raw, !rule.mods.is_empty());
    if skip_tokens(&tokens) {
        return vec![rule.clone()];
    }

    let mut positive: Vec<String> = Vec::new();
    let mut negated: HashSet<String> = HashSet::new();
    let mut others: Vec<String> = Vec::new();
    for tok in &tokens {
        let low = tok.to_ascii_lowercase();
        if is_type_token(&low) {
            if let Some(rest) = low.strip_prefix('~') {
                if let Some(c) = alias_type(rest) {
                    negated.insert(c.to_string());
                }
            } else {
                positive.push(tok.clone());
            }
        } else {
            others.push(tok.clone());
        }
    }

    if let Some(first) = positive.first() {
        let canon = alias_type(&first.to_ascii_lowercase()).unwrap_or("other");
        let res = resource_for(canon);
        let mut new_tokens = tokens.clone();
        new_tokens.push(format!("redirect={}", res));
        let raw = format!("{}${}", base, new_tokens.join(","));
        return vec![Rule {
            kind: rule.kind,
            domain: rule.domain.clone(),
            mods: new_tokens,
            raw: Rc::from(raw),
        }];
    }

    let mut out: Vec<Rule> = Vec::new();
    for (typ, res) in TYPE_REDIRECT {
        if negated.contains(*typ) {
            continue;
        }
        let mut new_tokens = others.clone();
        new_tokens.push((*typ).to_string());
        new_tokens.push(format!("redirect={}", res));
        let raw = format!("{}${}", base, new_tokens.join(","));
        out.push(Rule {
            kind: rule.kind,
            domain: rule.domain.clone(),
            mods: new_tokens,
            raw: Rc::from(raw),
        });
    }
    out
}

/// 只展开优化后保留下来的规则，不改变原优化器的删留判定。
pub fn expand(parsed: &Parsed, kept: &[usize]) -> Vec<Rule> {
    let mut out: Vec<Rule> = Vec::with_capacity(kept.len());
    for &i in kept {
        out.extend(convert(&parsed.net[i]));
    }
    out
}
