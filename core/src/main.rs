//! fbcore：FusionBlock 的构建核心。解析、化简、Helium 抽取、元素隐藏归并、渲染、体检。

mod audit;
mod check;
mod compress;
mod cosmetic;
mod helium;
mod optimize;
mod redirect;
mod render;
mod rules;
mod syntax;

use rules::{Kind, Parsed, Rule};
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

struct Package {
    title: String,
    desc: String,
    sources: Vec<String>,
    check: bool,
}

struct Manifest {
    root: PathBuf,
    sources: HashMap<String, (String, String)>,
    inputs: HashMap<String, String>,
    packages: HashMap<String, Package>,
}

impl Manifest {
    fn resolve(&self, name: &str, lite: bool) -> Option<PathBuf> {
        if let Some((f, lf)) = self.sources.get(name) {
            let pick = if lite && !lf.is_empty() { lf } else { f };
            return Some(self.root.join("lists").join(pick));
        }
        if let Some(f) = self.inputs.get(name) {
            return Some(self.root.join(f));
        }
        None
    }
}

fn load_manifest(root: &Path, path: &Path) -> Result<Manifest, String> {
    let text = fs::read_to_string(path).map_err(|e| format!("读 manifest 失败: {}", e))?;
    let v: Value = serde_json::from_str(&text).map_err(|e| format!("manifest 不是合法 JSON: {}", e))?;

    let mut sources = HashMap::new();
    if let Some(obj) = v.get("sources").and_then(|x| x.as_object()) {
        for (k, s) in obj {
            let f = s.get("file").and_then(|x| x.as_str()).unwrap_or("");
            let lf = s.get("lite_file").and_then(|x| x.as_str()).unwrap_or("");
            sources.insert(k.clone(), (f.to_string(), lf.to_string()));
        }
    }
    let mut inputs = HashMap::new();
    if let Some(obj) = v.get("inputs").and_then(|x| x.as_object()) {
        for (k, s) in obj {
            let f = s.get("file").and_then(|x| x.as_str()).unwrap_or("");
            inputs.insert(k.clone(), f.to_string());
        }
    }
    let mut packages = HashMap::new();
    if let Some(obj) = v.get("packages").and_then(|x| x.as_object()) {
        for (k, p) in obj {
            let _builder = p.get("builder").and_then(|x| x.as_str()).unwrap_or("optimize");
            let srcs = p
                .get("sources")
                .and_then(|x| x.as_array())
                .map(|a| {
                    a.iter()
                        .filter_map(|s| s.as_str().map(|s| s.to_string()))
                        .collect()
                })
                .unwrap_or_else(Vec::new);
            packages.insert(
                k.clone(),
                Package {
                    title: p.get("title").and_then(|x| x.as_str()).unwrap_or("").to_string(),
                    desc: p.get("desc").and_then(|x| x.as_str()).unwrap_or("").to_string(),
                    sources: srcs,
                    check: p.get("check").and_then(|x| x.as_bool()).unwrap_or(false),
                },
            );
        }
    }
    Ok(Manifest {
        root: root.to_path_buf(),
        sources,
        inputs,
        packages,
    })
}

fn atomic_write(path: &Path, text: &str) {
    if let Some(dir) = path.parent() {
        let _ = fs::create_dir_all(dir);
    }
    let tmp = path.with_file_name(format!(
        ".{}.part",
        path.file_name().unwrap().to_string_lossy()
    ));
    fs::write(&tmp, text).expect("写临时文件失败");
    fs::rename(&tmp, path).expect("替换失败");
}

/// CST 时间戳 2026.12.20.0102
fn now_stamp() -> String {
    if let Ok(s) = std::env::var("FB_STAMP") {
        if !s.is_empty() {
            return s;
        }
    }
    let secs = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0)
        + 8 * 3600;
    let days = (secs / 86400) as i64;
    let rem = secs % 86400;
    let (y, m, d) = civil_from_days(days);
    format!(
        "{:04}.{:02}.{:02}.{:02}{:02}",
        y,
        m,
        d,
        rem / 3600,
        (rem % 3600) / 60
    )
}

fn civil_from_days(z: i64) -> (i64, u32, u32) {
    let z = z + 719468;
    let era = if z >= 0 { z } else { z - 146096 } / 146097;
    let doe = (z - era * 146097) as u64;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    let y = yoe as i64 + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = (doy - (153 * mp + 2) / 5 + 1) as u32;
    let m = if mp < 10 { mp + 3 } else { mp - 9 } as u32;
    (if m <= 2 { y + 1 } else { y }, m, d)
}

fn parse_inputs(man: &Manifest, srcs: &[String], lite: bool) -> Parsed {
    let mut p = rules::Parser::new(None);
    for s in srcs {
        if let Some(path) = man.resolve(s, lite) {
            let name = path
                .file_name()
                .map(|x| x.to_string_lossy().to_string())
                .unwrap_or_else(|| s.clone());
            p.feed(path.to_string_lossy().as_ref(), &name);
        }
    }
    p.parsed
}


fn is_pure_block(r: &Rule) -> bool {
    r.kind == Kind::Net && (r.mods.is_empty() || r.mods.iter().all(|m| m == "all"))
}

fn mixed_files(man: &Manifest, pkg_name: &str, helium: bool) -> HashSet<String> {
    let mut out = HashSet::new();
    let pkg = match man.packages.get(pkg_name) {
        Some(p) => p,
        None => return out,
    };
    for key in ["oisd_big", "hagezi_pro", "stevenblack"] {
        if !pkg.sources.iter().any(|s| s == key) {
            continue;
        }
        if let Some(path) = man.resolve(key, helium) {
            if let Some(name) = path.file_name() {
                out.insert(name.to_string_lossy().to_string());
            }
        }
    }
    out
}

fn security_domains(man: &Manifest, helium: bool) -> HashSet<String> {
    let suffix = if helium { "-Helium" } else { "-Neon" };
    let mut out: HashSet<String> = HashSet::new();
    for base in ["Phishing", "Malware"] {
        let suffixed = format!("{}{}", base, suffix);
        let name = if man.packages.contains_key(&suffixed) {
            suffixed
        } else if man.packages.contains_key(base) {
            base.to_string()
        } else {
            continue;
        };
        let pkg = &man.packages[&name];
        let parsed = parse_inputs(man, &pkg.sources, helium);
        let work: Parsed = if helium {
            helium::build_helium(&parsed, None, false).0
        } else {
            parsed
        };
        let res = optimize::optimize(&work);
        for idx in res.kept {
            let r = &work.net[idx];
            if is_pure_block(r) {
                out.insert(r.domain.clone());
            }
        }
    }
    out
}

fn mixed_only(work: &Parsed, domain: &str, mixed: &HashSet<String>) -> bool {
    let mask = match work.domain_sources.get(domain) {
        Some(m) if *m != 0 => *m,
        _ => return false,
    };
    for (i, name) in work.source_names.iter().enumerate() {
        let bit = 1u64 << i;
        if mask & bit != 0 && !mixed.contains(name) {
            return false;
        }
    }
    true
}

fn main() {
    let mut argv: Vec<String> = std::env::args().skip(1).collect();
    // 语法校验：fbcore syntax <文件...>
    if argv.first().map(|s| s.as_str()) == Some("syntax") {
        let files: Vec<String> = argv.drain(1..).collect();
        if files.is_empty() {
            eprintln!("用法: fbcore syntax <文件...>");
            std::process::exit(2);
        }
        std::process::exit(syntax::run(&files));
    }
    // 关注组全量清单：fbcore audit-watch [--root <仓库>]
    if argv.first().map(|s| s.as_str()) == Some("audit-watch") {
        let mut root = PathBuf::from(".");
        let mut i = 1;
        while i < argv.len() {
            if argv[i] == "--root" && i + 1 < argv.len() {
                root = PathBuf::from(&argv[i + 1]);
                i += 2;
            } else {
                i += 1;
            }
        }
        match audit::render(&root) {
            Ok(text) => {
                print!("{}", text);
                std::process::exit(0);
            }
            Err(e) => {
                eprintln!("{}", e);
                std::process::exit(1);
            }
        }
    }
    // 统计实际有效规则数：fbcore count <文件...>
    if argv.first().map(|s| s.as_str()) == Some("count") {
        let files: Vec<String> = argv.drain(1..).collect();
        if files.is_empty() {
            eprintln!("用法: fbcore count <文件...>");
            std::process::exit(2);
        }
        let mut failed = false;
        for file in files {
            match std::fs::read_to_string(&file) {
                Ok(text) => {
                    println!("{}\t{}", compress::effective_rule_count(&text), file);
                }
                Err(e) => {
                    eprintln!("{}: {}", file, e);
                    failed = true;
                }
            }
        }
        std::process::exit(if failed { 1 } else { 0 });
    }
    let mut args: Vec<String> = argv;
    let args = args.drain(..);
    let mut args = args.fuse();
    let mut root = PathBuf::from(".");
    let mut manifest_path: Option<PathBuf> = None;
    let mut stamp = String::new();
    let mut only: Option<Vec<String>> = None;

    let _cmd = args.next().unwrap_or_else(|| "build".to_string());
    while let Some(a) = args.next() {
        match a.as_str() {
            "--root" => root = PathBuf::from(args.next().unwrap()),
            "--manifest" => manifest_path = Some(PathBuf::from(args.next().unwrap())),
            "--stamp" => stamp = args.next().unwrap(),
            "--packages" => {
                only = Some(
                    args.next()
                        .unwrap()
                        .split(',')
                        .map(|s| s.to_string())
                        .collect::<Vec<_>>(),
                )
            }
            _ => {}
        }
    }
    let manifest_path = manifest_path.unwrap_or_else(|| root.join("tools").join("manifest.json"));
    let man = match load_manifest(&root, &manifest_path) {
        Ok(m) => m,
        Err(e) => {
            eprintln!("{}", e);
            std::process::exit(2);
        }
    };
    let stamp = if stamp.is_empty() { now_stamp() } else { stamp };

    // 上游文件名集合，用来判断 Ads-Helium 的「专用源」
    let hand: HashSet<String> = man.inputs.values().cloned().collect();
    let ads_files: HashSet<String> = man
        .packages
        .get("Ads-Neon")
        .or_else(|| man.packages.get("Ads"))
        .map(|p| {
            p.sources
                .iter()
                .filter_map(|s| man.resolve(s, true))
                .map(|p| p.file_name().unwrap().to_string_lossy().to_string())
                .collect()
        })
        .unwrap_or_default();

    let family = |name: &str| -> String {
        name.strip_suffix("-Helium")
            .or_else(|| name.strip_suffix("-Neon"))
            .unwrap_or(name)
            .to_string()
    };
    let mut bases: Vec<String> = Vec::new();
    for name in man.packages.keys() {
        let base = family(name);
        if !bases.contains(&base) {
            bases.push(base);
        }
    }
    bases.sort();

    let timing = std::env::var("FB_TIMING").is_ok();
    let mut summary: Vec<Value> = Vec::new();
    let mut missing: Vec<String> = Vec::new();

    for base in bases.iter() {
        let t_base = std::time::Instant::now();
        let neon_key = format!("{}-Neon", base);
        let normal_name = if man.packages.contains_key(&neon_key) {
            neon_key
        } else {
            base.clone()
        };
        let normal = man.packages.get(&normal_name);
        let helium_name = format!("{}-Helium", base);
        let he_pkg = man.packages.get(&helium_name);
        if let Some(list) = &only {
            let has_n = normal
                .map(|_| list.iter().any(|x| x == &normal_name))
                .unwrap_or(false);
            let has_h = he_pkg
                .map(|_| list.iter().any(|x| x == &helium_name))
                .unwrap_or(false);
            if !has_n && !has_h {
                continue;
            }
        }
        let helium_srcs = he_pkg.map(|p| p.sources.clone()).unwrap_or_default();
        let norm_srcs = normal.map(|p| p.sources.clone()).unwrap_or_default();
        let srcs: Vec<String> = {
            let mut v = normal.map(|p| p.sources.clone()).unwrap_or_default();
            for s in helium_srcs.iter() {
                if !v.contains(s) {
                    v.push(s.clone());
                }
            }
            v
        };

        let w_norm = normal.is_some()
            && only
                .as_ref()
                .map(|l| l.iter().any(|x| x == &normal_name))
                .unwrap_or(true);
        let w_helium = he_pkg.is_some()
            && only
                .as_ref()
                .map(|l| l.iter().any(|x| x == &helium_name))
                .unwrap_or(true);
        if !w_norm && !w_helium {
            continue;
        }

        // 缺输入检查：Neon 要全量文件，Helium 要上游精简变体（没有变体的源仍用全量）
        let mut absent = false;
        for s in srcs.iter() {
            for lite in [false, true] {
                if lite && !w_helium {
                    continue;
                }
                if !lite && !w_norm && he_pkg.is_some() {
                    continue;
                }
                match man.resolve(s, lite) {
                    Some(p) if p.is_file() => {}
                    Some(p) => {
                        missing.push(format!(
                            "[{}] 缺输入 {}",
                            base,
                            p.strip_prefix(&man.root).unwrap_or(&p).display()
                        ));
                        absent = true;
                    }
                    None => {
                        missing.push(format!("[{}] 引用未知的源 {}", base, s));
                        absent = true;
                    }
                }
            }
        }
        if absent {
            continue;
        }

        let norm_paths: Vec<PathBuf> = if w_norm {
            normal.map(|p| p.sources.iter().filter_map(|s| man.resolve(s, false)).collect())
                .unwrap_or_default()
        } else {
            Vec::new()
        };
        let helium_paths: Vec<PathBuf> = if w_helium {
            he_pkg.map(|p| p.sources.iter().filter_map(|s| man.resolve(s, true)).collect())
                .unwrap_or_default()
        } else {
            Vec::new()
        };
        let same_inputs = w_norm && w_helium && norm_paths == helium_paths;
        let sec_helium = if base == "Ads" && w_helium && he_pkg.is_some() {
            Some(security_domains(&man, true))
        } else {
            None
        };
        let sec_neon = if base == "Ads" && w_norm && normal.is_some() {
            Some(security_domains(&man, false))
        } else {
            None
        };

        let parsed_norm: Option<Parsed> = if w_norm {
            let tp = std::time::Instant::now();
            let p = parse_inputs(&man, &norm_srcs, false);
            if timing {
                eprintln!("[t] parse {} {:.2}s", base, tp.elapsed().as_secs_f64());
            }
            Some(p)
        } else {
            None
        };

        // 同名 Helium 先建：Helium 吃了上游精简变体时输入不同，得单独解析一遍
        if w_helium {
            if let Some(pkg) = he_pkg {
                let owned: Option<Parsed> = if same_inputs {
                    None
                } else {
                    let tp = std::time::Instant::now();
                    let p = parse_inputs(&man, &helium_srcs, true);
                    if timing {
                        eprintln!("[t] parse {} (helium) {:.2}s", base, tp.elapsed().as_secs_f64());
                    }
                    Some(p)
                };
                let src_parsed: &Parsed = if same_inputs {
                    parsed_norm.as_ref().unwrap()
                } else {
                    owned.as_ref().unwrap()
                };
                let ads = if base == "Ads" {
                    Some(
                        ads_files
                            .iter()
                            .filter(|f| !hand.contains(*f))
                            .cloned()
                            .collect::<HashSet<String>>(),
                    )
                } else {
                    None
                };
                let (lp, lstat) = helium::build_helium(src_parsed, ads.as_ref(), base == "Annoyance");
                eprintln!(
                    "=== {}\n== Helium 抽取\n   核心域名 {}（专用源 {} / 跨源共识 {} / 广告词命中 {} / 祖先覆盖 -{}）",
                    helium_name, lstat.core, lstat.dedicated, lstat.consensus, lstat.adword, lstat.ancestor
                );
                eprintln!("   候选规则 {}（含例外 {}）", lp.net.len(), lstat.exc);
                finish(&man, &helium_name, pkg, lp, &stamp, &mut summary, sec_helium.as_ref());
            }
        }

        if let Some(pkg) = normal {
            if w_norm {
                finish(&man, &normal_name, pkg, parsed_norm.unwrap(), &stamp, &mut summary, sec_neon.as_ref());
            }
        }
        if timing {
            eprintln!("[t] base {} 合计 {:.2}s", base, t_base.elapsed().as_secs_f64());
        }
    }

    if !missing.is_empty() {
        for m in missing.iter() {
            eprintln!("{}", m);
        }
        std::process::exit(2);
    }

    let json = Value::Array(summary);
    println!("{}", serde_json::to_string(&json).unwrap());
}

fn finish(
    man: &Manifest,
    name: &str,
    pkg: &Package,
    work: Parsed,
    stamp: &str,
    summary: &mut Vec<Value>,
    security: Option<&HashSet<String>>,
) {
    let timing = std::env::var("FB_TIMING").is_ok();
    let t0 = std::time::Instant::now();
    let mut result = optimize::optimize(&work);
    if let Some(sec) = security {
        if !sec.is_empty() {
            let mixed = mixed_files(man, name, name.ends_with("-Helium"));
            let kept_new: Vec<usize> = result
                .kept
                .iter()
                .copied()
                .filter(|i| {
                    let r = &work.net[*i];
                    !(is_pure_block(r)
                        && sec.contains(&r.domain)
                        && mixed_only(&work, &r.domain, &mixed))
                })
                .collect();
            let removed = result.kept.len() - kept_new.len();
            if removed > 0 {
                eprintln!(
                    "    跨列表去重：删除 {} 条 Ads 中仅混合源带来的安全类重复域名",
                    removed
                );
            }
            result.kept = kept_new;
        }
    }
    if timing {
        eprintln!("[t] optimize {} {:.2}s", name, t0.elapsed().as_secs_f64());
    }
    let kept: &[usize] = &result.kept;
    let kept_rules = redirect::expand(&work, kept);

    let report = render::render_optimize(&work, &result);

    let tc = std::time::Instant::now();
    let (merged_all, cstats) = cosmetic::merge_cosmetic(&work.cosmetic);
    if timing {
        eprintln!("[t] cosmetic {} {:.2}s", name, tc.elapsed().as_secs_f64());
    }
    if cstats.saved > 0 {
        eprintln!(
            "    元素隐藏归并：{} 组，{} -> {} 行（省 {}）",
            cstats.merged_groups, cstats.input, cstats.out, cstats.saved
        );
    }
    // 没省下行就沿用原顺序，和 Python 侧保持一致
    let merged = if cstats.saved > 0 {
        merged_all
    } else {
        work.cosmetic.clone()
    };

    let t1 = std::time::Instant::now();
    let product = render::render_product(&pkg.title, &pkg.desc, &work, &kept_rules, &merged, stamp);
    if timing {
        eprintln!("[t] render {} {:.2}s", name, t1.elapsed().as_secs_f64());
    }
    let out_path = man.root.join(format!("FusionBlock-{}.txt", name));
    let tw = std::time::Instant::now();
    atomic_write(&out_path, &product);
    if timing {
        eprintln!("[t] write {} {:.2}s", name, tw.elapsed().as_secs_f64());
    }

    let stem = format!("FusionBlock-{}", name);
    let size = fs::metadata(&out_path).map(|m| m.len()).unwrap_or(0);
    let mb = size as f64 / 1048576.0;
    let rules = compress::effective_rule_count(&product);
    let report_text = format!(
        "{}\n\n== 产物\n   实际有效条目 {}（压缩后，与 latest.json 一致）\n",
        report, rules
    );
    atomic_write(
        &man.root.join("reports").join(format!("{}-REPORT.txt", stem)),
        &report_text,
    );
    eprintln!("=== {}\n{}", name, report_text);

    let mut entry = serde_json::Map::new();
    entry.insert("name".into(), Value::String(name.to_string()));
    entry.insert("rules".into(), Value::from(rules));
    entry.insert("net".into(), Value::from(kept_rules.len()));
    entry.insert("exc".into(), Value::from(work.exc.len()));
    entry.insert("cosmetic".into(), Value::from(merged.len()));
    entry.insert("raw".into(), Value::from(work.raw.len()));
    entry.insert("mb".into(), Value::from((mb * 100.0).round() / 100.0));

    if pkg.check {
        let tc = std::time::Instant::now();
        let refs: Vec<&Rule> = kept_rules.iter().collect();
        let res = check::inspect(&refs, &work.raw);
        if timing {
            eprintln!("[t] check {} {:.2}s", name, tc.elapsed().as_secs_f64());
        }
        let text = check::render(&format!("FusionBlock-{}.txt", name), &res);
        atomic_write(
            &man.root.join("reports").join(format!("{}-CHECK.txt", stem)),
            &(text + "\n"),
        );
        entry.insert("severe".into(), Value::from(res.severe_count()));
        entry.insert("watch".into(), Value::from(res.watch.len()));
        entry.insert("known_func".into(), Value::from(res.known_func.len()));
        entry.insert("minor".into(), Value::from(res.minor.len()));
        eprintln!(
            "=== 体检 {}：严重 {} / 关注 {} / 已知功能域 {} / 轻微 {}",
            name,
            res.severe_count(),
            res.watch.len(),
            res.known_func.len(),
            res.minor.len()
        );
    }

    summary.push(Value::Object(entry));
}
