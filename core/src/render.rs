//! 产物与报告渲染。格式与 fusionblock/output.py、report.py 逐字节对齐。

use crate::check::CheckResult;
use crate::optimize::OptResult;
use crate::rules::Parsed;

fn unique_sorted(items: impl Iterator<Item = String>) -> Vec<String> {
    let mut v: Vec<String> = items.collect();
    v.sort();
    v.dedup();
    v
}

pub fn render_product(
    pkg_title: &str,
    pkg_desc: &str,
    parsed: &Parsed,
    kept: &[usize],
    cosmetic: &[String],
    stamp: &str,
) -> String {
    let exc = unique_sorted(parsed.exc.iter().map(|r| r.raw.to_string()));
    let net = unique_sorted(kept.iter().map(|i| parsed.net[*i].raw.to_string()));
    let cos = unique_sorted(cosmetic.iter().cloned());
    let raw = unique_sorted(parsed.raw.iter().map(|r| r.to_string()));

    let mut lines: Vec<String> = Vec::new();
    lines.push(format!("! Title: {}", pkg_title));
    lines.push(format!("! Description: {}", pkg_desc));
    lines.push(format!("! Version: {}", stamp));
    lines.push("! Expires: 7 days".to_string());
    lines.push("! Homepage: https://liu134921.github.io/FusionBlock/".to_string());
    lines.push("! Issues: https://github.com/Liu134921/FusionBlock/issues".to_string());
    lines.push("! License: 脚本 MIT，规则版权归各上游作者".to_string());
    lines.push(String::new());
    lines.push(format!("! ===== 例外规则 ({}) =====", exc.len()));
    lines.push(String::new());
    lines.extend(exc);
    lines.push(String::new());
    lines.push(format!("! ===== 网络规则 ({}) =====", net.len()));
    lines.push(String::new());
    lines.extend(net);
    if !cos.is_empty() {
        lines.push(String::new());
        lines.push(format!("! ===== 元素隐藏 ({}) =====", cos.len()));
        lines.push(String::new());
        lines.extend(cos);
    }
    if !raw.is_empty() {
        lines.push(String::new());
        lines.push(format!("! ===== 原样保留 ({}) =====", raw.len()));
        lines.push(String::new());
        lines.extend(raw);
    }
    let mut out = lines.join("\n");
    out.push('\n');
    out
}

pub fn render_optimize(parsed: &Parsed, result: &OptResult) -> String {
    let mut rep: Vec<String> = Vec::new();
    let net = &parsed.net;
    let net_domains = net.iter().filter(|r| r.kind == crate::rules::Kind::Net).count();
    let net_paths = net.iter().filter(|r| r.kind == crate::rules::Kind::Path).count();
    rep.push("== 输入".to_string());
    rep.push(format!(
        "   域名规则 {} / 路径规则 {} / 例外 {} / 元素隐藏 {} / 原样保留 {}",
        net_domains,
        net_paths,
        parsed.exc.len(),
        parsed.cosmetic.len(),
        parsed.raw.len()
    ));
    if !parsed.stats.is_empty() {
        let body: Vec<String> = parsed
            .stats
            .entries()
            .iter()
            .map(|(k, v)| format!("'{}': {}", k, v))
            .collect();
        rep.push(format!("   载入阶段：{{{}}}", body.join(", ")));
    }
    rep.push(String::new());

    rep.push("== 优化".to_string());
    for (k, v) in result.stats.iter() {
        rep.push(format!("   {:<6} -{}", k, v));
    }
    let total = net.len();
    let kept = result.kept.len();
    let pct = 100.0 * kept as f64 / total.max(1) as f64;
    rep.push(format!("   合计删除 {}，保留 {}（{:.1}%）", total - kept, kept, pct));
    rep.push(String::new());

    rep.push("== 样例".to_string());
    for (k, v) in result.samples.iter() {
        rep.push(format!("   [{}]", k));
        for s in v.iter() {
            rep.push(format!("      {}", s));
        }
    }
    rep.push(String::new());

    rep.push("== 合并候选（父域下纯子域规则 >=8 条，只建议不改动）".to_string());
    if result.merge.is_empty() {
        rep.push("   无".to_string());
    } else {
        for (k, v) in result.merge.iter().take(15) {
            rep.push(format!("   {:<42} {} 条", k, v));
        }
    }
    rep.join("\n")
}

pub fn render_check(name: &str, res: &CheckResult) -> String {
    crate::check::render(name, res)
}
