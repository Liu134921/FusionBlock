#!/bin/bash
# FusionBlock 上游拉取 v3
#
# 源清单不在本文件里 —— 全部读 tools/manifest.json。
# 加/换上游只改 manifest.json 一处：拉取、缺失检查、进哪个包自动跟着走。
#
# 用法： bash tools/fetch_ci.sh                   GitHub Actions（海外 runner，直连）
#        GH_FALLBACK=1 bash tools/fetch_ci.sh     本地/国内网络，raw.githubusercontent.com 自动走镜像
set -u
cd "$(dirname "$0")/.."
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

last_group=''
while IFS=$'\t' read -r name url file group; do
  if [ "$group" != "$last_group" ]; then
    echo "--- $group"
    last_group=$group
  fi
  dl "$url" "$file"
done < <(python3 tools/manifest.py urls)

echo '--- 预处理（anti-AD 纯域名格式；v3.1 起 optimize.py 已能直接消化，此步保留兼容）'
while IFS=$'\t' read -r name file src recipe; do
  if [ -s "$src" ]; then
    SRC="$src" OUT="lists/$file" bash -c "$recipe"
    echo "  归一 $(wc -l < "lists/$file") 条"
  fi
done < <(python3 tools/manifest.py derived)

echo '--- 缺失检查（清单由 manifest.json 的包组合自动推导）'
miss=0
while read -r f; do
  [ -s "lists/$f" ] || { echo "缺 $f"; miss=$((miss+1)); }
done < <(python3 tools/manifest.py files)
[ "$miss" -eq 0 ] || { echo "缺失 $miss 个，中止"; exit 1; }

# 拉了但没进任何包的源：不会出现在产物里，说明 manifest.json 漏配了
unused=$(python3 tools/manifest.py unused)
if [ -n "$unused" ]; then
  echo "--- 警告：以下源没进任何产物包"
  echo "$unused" | sed 's/^/  /'
fi

echo '--- 实测失效的源（勿再加回）'
python3 tools/manifest.py note
exit 0
