#!/bin/bash
# FusionBlock 上游拉取 v2
# 新增 11 个源；raw.githubusercontent.com 不通时自动回退 gh-proxy.org 镜像。
# 用法： bash tools/fetch_ci.sh          (GitHub Actions，直连)
#        GH_FALLBACK=1 bash tools/fetch_ci.sh   (本地/国内网络，自动走镜像)
set -u
mkdir -p lists
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
GH='https://gh-proxy.org/https://raw.githubusercontent.com/'
RAW='https://raw.githubusercontent.com/'

# 把 raw.githubusercontent.com 换成镜像前缀（仅 GH_FALLBACK=1 时）
mirror(){
  case "$1" in
    "$RAW"*) [ "${GH_FALLBACK:-0}" = "1" ] && echo "${GH}${1#$RAW}" || echo "$1" ;;
    *) echo "$1" ;;
  esac
}

dl(){
  url=$(mirror "$1"); out=$2
  code=000; sz=0
  for attempt in 1 2 3; do
    code=$(curl -sSL --max-time 180 --retry 1 -A "$UA" -o "lists/$out" -w '%{http_code}' "$url" 2>/dev/null)
    sz=$(stat -c%s "lists/$out" 2>/dev/null || echo 0)
    [ "$sz" -gt 1000 ] && break
    sleep 4
  done
  if [ "$sz" -gt 1000 ]; then
    echo "  OK   $out  ${sz}B  (HTTP $code)"
  else
    echo "  FAIL $out  ${sz}B  (HTTP $code)"
    rm -f "lists/$out"
  fi
}

echo '--- 原有源'
dl 'https://filters.adtidy.org/android/filters/2_optimized.txt'                                adguard_base.txt
dl 'https://filters.adtidy.org/android/filters/11_optimized.txt'                               adguard_mobile.txt
dl 'https://filters.adtidy.org/android/filters/224_optimized.txt'                              adguard_chinese.txt
dl 'https://easylist-downloads.adblockplus.org/easylistchina.txt'                              easylistchina.txt
dl "${RAW}hagezi/dns-blocklists/main/adblock/light.txt"                                        hagezi_light.txt
dl "${RAW}217heidai/adblockfilters/main/rules/adblockfilters.txt"                              heidai.txt
dl "${RAW}xinggsf/Adblock-Plus-Rule/master/rule.txt"                                           xinggsf.txt
dl "${RAW}uBlockOrigin/uAssets/master/filters/unbreak.txt"                                     unbreak.txt
dl "${RAW}privacy-protection-tools/anti-AD/master/anti-ad-adguard.txt"                         antiad.txt
dl 'https://easylist.to/easylist/easyprivacy.txt'                                              EasyPrivacy.txt
dl 'https://malware-filter.gitlab.io/malware-filter/phishing-filter-ag.txt'                    Phishing.txt

echo '--- 新增源（2026-11-28 实测可达）'
# 内容规则类 → 进 Ads 主列表
dl 'https://easylist-downloads.adblockplus.org/easylist.txt'                                   easylist.txt
dl "${RAW}banbendalao/ADgk/master/ADgk.txt"                                                    adgk.txt
dl "${RAW}cjx82630/cjxlist/master/cjx-annoyance.txt"                                           cjx_annoyance.txt
dl "${RAW}uBlockOrigin/uAssets/master/filters/privacy.txt"                                     ublock_privacy.txt
dl 'https://small.oisd.nl/'                                                                    oisd_small.txt
# 骚扰元素类 → 单独成包
dl 'https://secure.fanboy.co.nz/fanboy-annoyance.txt'                                          fanboy_annoyance.txt
dl 'https://secure.fanboy.co.nz/fanboy-cookiemonster.txt'                                      fanboy_cookie.txt
# DNS 层 → 单独成包
dl 'https://filters.adtidy.org/extension/ublock/filters/15.txt'                                adguard_dnsfilter.txt
dl 'https://big.oisd.nl/'                                                                      oisd_big.txt
dl 'https://pgl.yoyo.org/adservers/serverlist.php?hostformat=adblockplus&showintro=0&mimetype=plaintext' yoyo.txt
dl "${RAW}privacy-protection-tools/anti-AD/master/anti-ad-domains.txt"                         antiad_domains.txt

echo '--- 新增源（2026-12-05 NextDNS 官方定义集，探活通过）'
# NextDNS 官方推荐组合（nextdns/blocklists 的 nextdns-recommended），hosts 格式现成支持
dl "${RAW}StevenBlack/hosts/master/hosts"                                                              stevenblack.txt
dl "${RAW}jdlingyu/ad-wars/master/hosts"                                                               adwars.txt
dl "${RAW}tiuxo/hosts/master/ads"                                                                      tiuxo_ads.txt
# Disconnect 官方列表（纯域名格式，optimize.py v3.1 起直接支持）
dl 'https://s3.amazonaws.com/lists.disconnect.me/simple_ad.txt'                                        disconnect_ads.txt
dl 'https://s3.amazonaws.com/lists.disconnect.me/simple_malvertising.txt'                              disconnect_malvert.txt
# AdGuard 官方社交过滤（NextDNS 定义集 adguard-social-media-filter，标准 AdGuard 格式）
dl 'https://filters.adtidy.org/android/filters/4_optimized.txt'                                        adguard_social.txt
# 不接：disconnect simple_tracking 仅 613B/38 行，低于拉取门槛且根域已被 EasyPrivacy 全覆盖
# 不接：adguard-tracking-protection-filter 误杀风险高（拦功能型 API），与本项目「宁可少拦」原则冲突

echo '--- anti-AD 纯域名格式归一（v3.1 后 optimize.py 可直接消化纯域名，此步保留兼容）'
if [ -s lists/antiad_domains.txt ]; then
  grep -vE '^(#|$)' lists/antiad_domains.txt \
    | grep -vE '\||@@|##|\*|\^|\$|/' \
    | awk '{print "||"tolower($0)"^"}' > lists/antiad_norm.txt
  echo "  归一 $(wc -l < lists/antiad_norm.txt) 条"
fi

echo '--- 实测失效的源（勿再加回，2026-11-28 核验）'
cat <<'NOTE'
  easylist-downloads.adblockplus.org/easylist-cookie.txt   404（已改名，用 fanboy-cookiemonster 替代）
  filters.adtidy.org/extension/adguard-android/filters/15.txt   404（DNS filter 在 ublock 目录下）
  urlhaus.abuse.ch/downloads/hostfile/                     410 Gone（官方已下线该导出）
  raw.../hagezi/dns-blocklists/main/adblock/normal.txt     404（目录结构调整，light 仍可用）
  raw.../jiekouAD/jiekouAD/master/jiekouAD.txt             404
  raw.../halflife/list/master/ad-filter.txt                404
  raw.../uBlockOrigin/uAssets/master/filters/annoyances.txt 仅 417B，是索引文件不是规则
NOTE

echo '--- 缺失检查'
miss=0
for f in adguard_base.txt adguard_mobile.txt adguard_chinese.txt easylistchina.txt \
         hagezi_light.txt heidai.txt antiad.txt EasyPrivacy.txt Phishing.txt xinggsf.txt unbreak.txt \
         easylist.txt adgk.txt cjx_annoyance.txt ublock_privacy.txt oisd_small.txt \
         fanboy_annoyance.txt fanboy_cookie.txt adguard_dnsfilter.txt oisd_big.txt yoyo.txt antiad_norm.txt \
         stevenblack.txt adwars.txt tiuxo_ads.txt disconnect_ads.txt disconnect_malvert.txt adguard_social.txt; do
  [ -s "lists/$f" ] || { echo "缺 $f"; miss=$((miss+1)); }
done
[ "$miss" -eq 0 ] || { echo "缺失 $miss 个，中止"; exit 1; }
exit 0
