//! Helium：同名 Neon 各配一份轻量版。只留纯域名层，Ads 额外按跨源共识筛。

use crate::rules::{Kind, Parsed, Rule};
use std::collections::HashSet;

const AD_LABELS: [&str; 31] = [
    "ad", "ads", "advert", "adserver", "adservice", "stat", "stats", "track", "tracker", "log",
    "logs", "report", "analytics", "ana", "ping", "beacon", "click", "monitor", "metric", "promo",
    "marketing", "mkt", "sdk", "event", "collect", "crash", "trace", "gdt", "dsp", "ssp", "adx",
];
const CONSENSUS: usize = 3;

fn is_adword(domain: &str) -> bool {
    let labels: Vec<&str> = domain.split('.').collect();
    labels[..labels.len().saturating_sub(1)]
        .iter()
        .any(|l| AD_LABELS.contains(l))
}

pub struct HeliumStats {
    pub core: usize,
    pub dedicated: usize,
    pub consensus: usize,
    pub adword: usize,
    pub ancestor: usize,
    pub exc: usize,
    pub generic: usize,
}

fn plain(mods: &[String]) -> bool {
    mods.iter().all(|m| m == "all")
}

pub fn build_helium(
    parsed: &Parsed,
    ad_sources: Option<&HashSet<String>>,
    generic_cosmetic: bool,
) -> (Parsed, HeliumStats) {
    let mut st = HeliumStats {
        core: 0,
        dedicated: 0,
        consensus: 0,
        adword: 0,
        ancestor: 0,
        exc: 0,
        generic: 0,
    };
    // 源名 -> 编号，共识判定按编号算
    let ad_mask: Option<u64> = ad_sources.map(|names| {
        names.iter().fold(0u64, |m, n| {
            match parsed.source_names.iter().position(|x| x == n) {
                Some(i) => m | (1u64 << i),
                None => m,
            }
        })
    });
    let mut core: HashSet<String> = HashSet::new();
    for (domain, sources) in parsed.domain_sources.iter() {
        match ad_sources {
            None => {
                core.insert(domain.clone());
                st.dedicated += 1;
            }
            Some(_) => {
                let ads = ad_mask.unwrap();
                let from_ads = sources & ads != 0;
                if !from_ads {
                    core.insert(domain.clone());
                    st.dedicated += 1;
                } else if sources.count_ones() >= CONSENSUS as u32 {
                    core.insert(domain.clone());
                    st.consensus += 1;
                } else if is_adword(domain) {
                    core.insert(domain.clone());
                    st.adword += 1;
                }
            }
        }
    }

    // 父域已进 core 的子域不再单列，省行
    let mut pruned: HashSet<String> = HashSet::new();
    for d in core.iter() {
        let parts: Vec<&str> = d.split('.').collect();
        let mut covered = false;
        for i in 1..parts.len().saturating_sub(1) {
            if core.contains(&parts[i..].join(".")) {
                covered = true;
                break;
            }
        }
        if covered {
            st.ancestor += 1;
        } else {
            pruned.insert(d.clone());
        }
    }

    let mut net: Vec<Rule> = Vec::new();
    for r in parsed.net.iter() {
        if r.kind != Kind::Net || !plain(&r.mods) {
            continue;
        }
        if pruned.contains(&r.domain) {
            net.push(r.clone());
        }
    }

    let mut exc: Vec<Rule> = Vec::new();
    for r in parsed.exc.iter() {
        if r.kind != Kind::Exc || !plain(&r.mods) {
            continue;
        }
        exc.push(r.clone());
        st.exc += 1;
    }

    let mut cosmetic: Vec<String> = Vec::new();
    if generic_cosmetic {
        for line in parsed.cosmetic.iter() {
            if line.trim_start().starts_with('#') {
                cosmetic.push(line.trim().to_string());
            }
        }
        st.generic = cosmetic.len();
    }

    st.core = pruned.len();
    let mut out = Parsed::default();
    out.net = net;
    out.exc = exc;
    out.cosmetic = cosmetic;
    out.domain_sources = parsed.domain_sources.clone();
    out.source_names = parsed.source_names.clone();
    (out, st)
}
