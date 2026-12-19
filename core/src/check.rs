//! 关键服务体检：拿「不能被拦」的域名清单去撞产物。

use crate::rules::{Kind, Rule};
use regex::Regex;
use std::collections::{HashMap, HashSet};
use std::sync::OnceLock;

const KEY: &[(&str, &[&str])] = &[
    ("微信", &["weixin.qq.com", "weixinbridge.com", "servicewechat.com", "wxs.qq.com", "wx.qq.com", "wechat.com", "weixin.qq.com.cn", "mmsns.qpic.cn", "wx.qlogo.cn", "mmbiz.qpic.cn", "res.wx.qq.com", "finder.video.qq.com"]),
    ("QQ", &["im.qq.com", "qzone.qq.com", "qpic.cn", "qqmail.com"]),
    ("支付宝", &["alipay.com", "alipayobjects.com", "alipay.cn", "mclient.alipay.com"]),
    ("淘宝天猫", &["taobao.com", "tmall.com", "alicdn.com"]),
    ("京东", &["jd.com", "360buyimg.com"]),
    ("B站", &["bilibili.com", "bilivideo.com", "hdslb.com"]),
    ("抖音", &["douyin.com", "byteimg.com", "amemv.com", "douyinpic.com"]),
    ("字节登录", &["login.bytedance.com", "sso.bytedance.com", "passport.bytedance.com"]),
    ("阿里登录", &["login.alibaba.com", "passport.alibaba.com", "login.taobao.com", "login.tmall.com", "login.alipay.com"]),
    ("网易云", &["music.163.com", "126.net"]),
    ("高德地图", &["amap.com"]),
    ("系统服务", &["oplus.com", "coloros.com", "heytapmobi.com", "heytap.com", "oppomobile.com"]),
    ("小米", &["mi.com", "xiaomi.com", "xiaomi.net"]),
    ("vivo", &["vivo.com", "vivo.com.cn"]),
    ("荣耀", &["honor.com", "hihonor.com"]),
    ("支付", &["tenpay.com", "unionpay.com"]),
];

fn adword() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(
            r"(^|\.)(ad|ads|advert|adserver|adservice|stat|stats|track|tracker|log|logs|report|analytics|ana|ping|beacon|click|monitor|metric|promo|marketing|mkt|sdk|event|collect|crash|trace|gdt)(\.|$)",
        )
        .unwrap()
    })
}
fn func_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| {
        Regex::new(r"clientlog|openmonitor|loggw|metriclog|logproxy|logcollection").unwrap()
    })
}
fn raw_dom_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"^\|\|([a-z0-9.-]+)\^$").unwrap())
}

pub struct CheckResult {
    pub severe: Vec<(String, String, String, Vec<String>)>,
    pub watch: Vec<(String, String, usize, Vec<String>)>,
    pub known_func: Vec<(String, String, usize)>,
    pub minor: Vec<(String, String, usize)>,
    pub plain_count: usize,
    pub path_count: usize,
}

impl CheckResult {
    pub fn severe_count(&self) -> usize {
        self.severe.len()
    }
}

pub fn inspect(net: &[&Rule], raw: &[std::rc::Rc<str>]) -> CheckResult {
    // 只借不拷：原来给每条规则 clone 一份 domain/raw，34 万条就是几十万次分配
    let mut pathy = 0usize;
    let mut extra: Vec<(String, String)> = Vec::new();
    for line in raw.iter() {
        let t = line.trim();
        if let Some(m) = raw_dom_re().captures(t) {
            extra.push((m[1].to_lowercase(), t.to_string()));
        }
    }

    let mut plain: Vec<(&str, &str)> = Vec::with_capacity(net.len() + extra.len());
    for r in net.iter() {
        if r.kind != Kind::Net || r.has_prefix("domain=") {
            pathy += 1;
            continue;
        }
        plain.push((r.domain.as_str(), &*r.raw));
    }
    for (d, l) in extra.iter() {
        plain.push((d.as_str(), l.as_str()));
    }

    let mut doms: HashSet<&str> = HashSet::with_capacity(plain.len());
    for (d, _) in plain.iter() {
        doms.insert(d);
    }
    let global: HashSet<&str> = net
        .iter()
        .filter(|r| r.is_global_domain())
        .map(|r| r.domain.as_str())
        .collect();

    let mut sorted: Vec<&str> = doms.iter().copied().collect();
    sorted.sort();

    // 倒排索引只为 KEY 里的域名建：原来给每个域名的每层后缀都建一条，
    // 30 万个域名就是上百万条 String，而查的时候只查 KEY 那几十个。
    let key_hosts: HashSet<&str> = KEY
        .iter()
        .flat_map(|(_, hosts)| hosts.iter().copied())
        .collect();
    let mut subs_of: HashMap<&str, Vec<&str>> = HashMap::new();
    for d in sorted.iter() {
        let mut idx = d.find('.');
        while let Some(i) = idx {
            let suffix = &d[i + 1..];
            if key_hosts.contains(suffix) {
                subs_of.entry(suffix).or_default().push(d);
            }
            idx = d[i + 1..].find('.').map(|j| j + i + 1);
        }
    }

    // 样例同样只存引用
    let mut sample: HashMap<&str, Vec<&str>> = HashMap::new();
    for (d, l) in plain.iter() {
        let got = sample.entry(d).or_default();
        if got.len() < 3 {
            got.push(l);
        }
    }

    let mut res = CheckResult {
        severe: Vec::new(),
        watch: Vec::new(),
        known_func: Vec::new(),
        minor: Vec::new(),
        plain_count: doms.len(),
        path_count: pathy,
    };

    let lines_of = |d: &str| -> Vec<String> {
        sample
            .get(d)
            .map(|v| v.iter().map(|x| x.to_string()).collect())
            .unwrap_or_default()
    };

    for (svc, hosts) in KEY.iter() {
        for h in hosts.iter() {
            let parts: Vec<&str> = h.split('.').collect();
            let mut hit: Option<String> = None;
            for i in 0..parts.len() {
                let suffix = parts[i..].join(".");
                if global.contains(suffix.as_str()) {
                    hit = Some(suffix);
                    break;
                }
            }
            if let Some(hit) = hit {
                let lines = lines_of(&hit);
                res.severe
                    .push((svc.to_string(), h.to_string(), hit, lines));
                continue;
            }
            if let Some(subs) = subs_of.get(*h) {
                if subs.is_empty() {
                    continue;
                }
                let mut func: Vec<&&str> = Vec::new();
                let mut non: Vec<&&str> = Vec::new();
                let mut adv: Vec<&&str> = Vec::new();
                for d in subs.iter() {
                    if func_re().is_match(d) {
                        func.push(d);
                    } else if adword().is_match(d) {
                        adv.push(d);
                    } else {
                        non.push(d);
                    }
                }
                if !non.is_empty() {
                    let mut lines: Vec<String> = Vec::new();
                    for d in non.iter() {
                        if let Some(x) = sample.get(*d) {
                            lines.extend(x.iter().map(|s| s.to_string()));
                        }
                        if lines.len() >= 3 {
                            break;
                        }
                    }
                    lines.truncate(3);
                    res.watch
                        .push((svc.to_string(), h.to_string(), non.len(), lines));
                } else if !func.is_empty() {
                    res.known_func
                        .push((svc.to_string(), h.to_string(), func.len()));
                } else if !adv.is_empty() {
                    res.minor
                        .push((svc.to_string(), h.to_string(), adv.len()));
                }
            }
        }
    }
    res
}

fn truncate(s: &str, n: usize) -> String {
    s.chars().take(n).collect()
}

pub fn render(name: &str, res: &CheckResult) -> String {
    let mut out: Vec<String> = Vec::new();
    out.push(format!("体检对象: {}", name));
    out.push(format!(
        "纯域名拦截 {} 个 / 路径类规则 {} 条（路径类不参与判定）",
        res.plain_count, res.path_count
    ));
    out.push(String::new());

    let dump = |out: &mut Vec<String>, title: &str, items: &[(String, String, String, Vec<String>)]| {
        out.push(format!("== {} ({})", title, items.len()));
        for it in items.iter() {
            out.push(format!("   [{}] {}  <- {}", it.0, it.1, it.2));
            for l in it.3.iter() {
                out.push(format!("        {}", truncate(l, 80)));
            }
        }
        if items.is_empty() {
            out.push("   无".to_string());
        }
        out.push(String::new());
    };
    let dump_count = |out: &mut Vec<String>, title: &str, items: &[(String, String, usize)]| {
        out.push(format!("== {} ({})", title, items.len()));
        for it in items.iter() {
            out.push(format!("   [{}] {}  子域 {} 个", it.0, it.1, it.2));
        }
        if items.is_empty() {
            out.push("   无".to_string());
        }
        out.push(String::new());
    };

    dump(&mut out, "严重：整个域名被拦", &res.severe);
    out.push(format!("== 关注：有子域被拦且不像广告 ({})", res.watch.len()));
    for it in res.watch.iter() {
        out.push(format!("   [{}] {}  <- {}", it.0, it.1, it.2));
        for l in it.3.iter() {
            out.push(format!("        {}", truncate(l, 80)));
        }
    }
    if res.watch.is_empty() {
        out.push("   无".to_string());
    }
    out.push(String::new());
    dump_count(&mut out, "已知功能域：日志/监控网关特征", &res.known_func);
    dump_count(&mut out, "轻微：只拦了广告子域", &res.minor);
    out.join("\n")
}
