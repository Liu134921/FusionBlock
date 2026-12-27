//! 「关注」组全量清单：从 Ads-Neon 体检报告和产物里列出被拦子域，供人工复核。

use regex::Regex;
use std::collections::HashSet;
use std::fs;
use std::path::Path;

struct Rule {
    raw: String,
    host: String,
}

fn domain_matches(host: &str, domain: &str) -> bool {
    host == domain
        || (host.len() > domain.len()
            && host.ends_with(domain)
            && host.as_bytes()[host.len() - domain.len() - 1] == b'.')
}

fn valid_host(host: &str) -> bool {
    !host.is_empty()
        && host
            .bytes()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'.' || b == b'-' || b == b'*')
}

fn push_rule(rules: &mut Vec<Rule>, raw: String) {
    let Some(rest) = raw.strip_prefix("||") else { return };
    let Some(host) = rest.find('^').map(|i| &rest[..i]) else { return };
    if valid_host(host) {
        let host = host.to_string();
        rules.push(Rule { raw, host });
    }
}

fn load_rules(path: &Path) -> Result<Vec<Rule>, String> {
    let text = fs::read_to_string(path).map_err(|e| format!("读 {} 失败: {}", path.display(), e))?;
    let mut rules = Vec::new();
    for line in text.lines() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('!') || line.starts_with("@@") {
            continue;
        }
        if let Some(pos) = line.find("*$to=") {
            let tail = line[pos + 5..].split(',').next().unwrap_or("");
            for host in tail.split('|') {
                if !host.is_empty() {
                    push_rule(&mut rules, format!("||{}^", host));
                }
            }
        } else if line.starts_with("||") {
            push_rule(&mut rules, line.to_string());
        }
    }
    Ok(rules)
}

fn protected(path: &Path) -> Result<HashSet<String>, String> {
    let text = fs::read_to_string(path).map_err(|e| format!("读 {} 失败: {}", path.display(), e))?;
    let mut out = HashSet::new();
    for line in text.lines() {
        let line = line.trim();
        if let Some(rest) = line.strip_prefix("@@||") {
            out.insert(rest.trim_end_matches('^').to_lowercase());
        }
    }
    Ok(out)
}

fn groups(path: &Path) -> Result<Vec<(String, String, usize)>, String> {
    let text = fs::read_to_string(path).map_err(|e| format!("读 {} 失败: {}", path.display(), e))?;
    let head_re = Regex::new(r"\s+\[(.+?)\]\s+(\S+)\s+<-\s+(\d+)").map_err(|e| e.to_string())?;
    let mut out = Vec::new();
    for line in text.lines() {
        if let Some(caps) = head_re.captures(line) {
            let brand = caps[1].to_string();
            let domain = caps[2].to_string();
            let count = caps[3].parse::<usize>().unwrap_or(0);
            out.push((brand, domain, count));
        }
    }
    Ok(out)
}

fn rules_under<'a>(domain: &str, rules: &'a [Rule]) -> Vec<&'a str> {
    let mut hits = Vec::new();
    for rule in rules {
        let matched = if rule.host.contains('*') {
            let tail = rule
                .host
                .rsplit('*')
                .next()
                .unwrap_or("")
                .trim_start_matches('.');
            domain_matches(tail, domain)
        } else {
            domain_matches(&rule.host, domain)
        };
        if matched {
            hits.push(rule.raw.as_str());
        }
    }
    hits
}

pub fn render(root: &Path) -> Result<String, String> {
    let check_path = root
        .join("reports")
        .join("FusionBlock-Ads-Neon-CHECK.txt");
    let product_path = root.join("FusionBlock-Ads-Neon.txt");
    let protect_path = root.join("tools").join("data").join("cn_protect.txt");

    let rules = load_rules(&product_path)?;
    let prot = protected(&protect_path)?;
    let gs = groups(&check_path)?;
    let suspect_re = Regex::new(
        r"(?i)(ipv\d|dns|img\d*|static|cdn|^api|api-|upload|download|login|sso|passport|mail|map|pay|search|socket|push|assets|media|video|sdk)",
    )
    .map_err(|e| e.to_string())?;

    let mut out = String::new();
    out.push_str("# 「关注」组全量清单\n\n");
    out.push_str("来源：reports/FusionBlock-Ads-Neon-CHECK.txt 的 watch 段 + FusionBlock-Ads-Neon.txt 的域名规则。\n");
    out.push_str("每组给出被拦的全部子域。「嫌疑」列是名字看起来像功能入口、需要人工确认的那些。\n\n");
    out.push_str("判定标准（按顺序）：\n");
    out.push_str("1. 有 HTTP 响应（403/405/400/503 都算服务在）→ 功能入口，进 cn_protect；\n");
    out.push_str("2. 只有 CNAME 落点指向业务域（图片/邮件/视频 CDN）→ 记录但标“待实测”；\n");
    out.push_str("3. 名字含 ad/adx/log/track/stat 且域名属于广告投放体系 → 广告端点，不动；\n");
    out.push_str("4. 都没有 → 未判定，留在表里等下一轮。\n\n");
    out.push_str("| 品牌 | 域名 | 报告点名 | 实际被拦 | 已保护 | 嫌疑未判 |\n");
    out.push_str("|---|---|---|---|---|---|\n");

    let mut detail: Vec<(String, String, Vec<&str>)> = Vec::new();
    let mut total = 0usize;
    let mut suspect_total = 0usize;
    for (brand, domain, count) in &gs {
        let subs = rules_under(domain, &rules);
        total += subs.len();
        let flagged: Vec<&str> = subs
            .iter()
            .copied()
            .filter(|s| suspect_re.is_match(s))
            .collect();
        let prot_in = prot.iter().filter(|h| domain_matches(h, domain)).count();
        suspect_total += flagged.len();
        out.push_str(&format!(
            "| {} | `{}` | {} | {} | {} | {} |\n",
            brand,
            domain,
            count,
            subs.len(),
            prot_in,
            flagged.len()
        ));
        if !flagged.is_empty() {
            detail.push((brand.clone(), domain.clone(), flagged));
        }
    }

    let protected_count = prot
        .iter()
        .filter(|h| gs.iter().any(|(_, d, _)| domain_matches(h, d)))
        .count();
    out.push_str(&format!(
        "\n合计：被拦子域 {}，已在保护里的 {}，启发式嫌疑 {}\n\n",
        total, protected_count, suspect_total
    ));
    out.push_str("## 需要人工确认的子域（已处理 = 已在 cn_protect 里）\n\n");
    for (brand, domain, flagged) in detail {
        out.push_str(&format!("### {} / `{}`\n", brand, domain));
        for r in flagged {
            let host = r[2..].split('^').next().unwrap_or("").to_lowercase();
            let mark = if prot.contains(&host) { "已处理" } else { "未判定" };
            out.push_str(&format!("- `{}`  [{}]\n", r, mark));
        }
        out.push('\n');
    }
    Ok(out)
}