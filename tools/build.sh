#!/bin/bash
# FusionBlock 构建：按 tools/manifest.json 出产物、跑体检、归拢报告。
# CI 与本地走同一条路径 —— 以前构建口径写在 build.yml 里，本地没法原样复现。
#
# 用法：bash tools/build.sh                全部包
#       bash tools/build.sh Ads DNS        只构建指定包
#       bash tools/build.sh --dry Ads      只打优化报告，不落盘
set -euo pipefail
cd "$(dirname "$0")/.."
: "${FB_STAMP:=$(TZ=Asia/Shanghai date +%Y.%m.%d.%H%M)}"
export FB_STAMP

dry=''
if [ "${1:-}" = '--dry' ]; then dry='--dry'; shift; fi
echo "构建版本 $FB_STAMP${dry:+（dry run）}"

targets=()
if [ "$#" -gt 0 ]; then targets=("$@"); else
  mapfile -t targets < <(python3 tools/manifest.py packages)
fi

for pkg in "${targets[@]}"; do
  builder=$(python3 tools/manifest.py builder "$pkg")
  case "$builder" in
    optimize)
      mapfile -t argv < <(python3 tools/manifest.py args "$pkg")
      for f in "${argv[@]}"; do
        case "$f" in
          lists/*|tools/data/*)
            [ -s "$f" ] || { echo "[$pkg] 缺输入 $f —— 先跑 tools/fetch_ci.sh"; exit 1; } ;;
        esac
      done
      echo "=== $pkg"
      python3 tools/optimize.py "${argv[@]}" --outdir . $dry
      ;;
    *)
      echo "[$pkg] 未知 builder: $builder"; exit 1 ;;
  esac
done

if [ -n "$dry" ]; then exit 0; fi

echo '=== 体检'
mapfile -t checks < <(python3 tools/manifest.py check)
for pkg in "${checks[@]}"; do
  out=$(python3 tools/manifest.py out "$pkg")
  if [ -f "$out" ]; then
    python3 tools/check_domains.py "$out"
  fi
done

echo '=== 跨格式导出'
while IFS=$'\t' read -r fmt src dest title; do
  if [ ! -s "$src" ]; then
    echo "[$fmt] 源产物 $src 不在，跳过（只构建了子集？）"
    continue
  fi
  echo "[$fmt] $src -> $dest"
  python3 tools/export.py --format "$fmt" --in "$src" --out "$dest" --title "$title"
done < <(python3 tools/manifest.py exports)

echo '=== 报告归拢'
mkdir -p reports
mv -f ./*-REPORT.txt ./*-CHECK.txt reports/ 2>/dev/null || true
