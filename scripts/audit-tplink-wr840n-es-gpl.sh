#!/usr/bin/env bash
set -euo pipefail

URL="https://static.tp-link.com/upload/gpl-code/2024/202411/20241111/WR840N_V6_20_GPL.tar.gz"
WORK="${RUNNER_TEMP:-/tmp}/wr840n-es-gpl-audit"
OUT="${GITHUB_WORKSPACE:-.}/wr840n-es-audit"
mkdir -p "$WORK" "$OUT"

curl --fail --location --retry 3 --retry-delay 2 "$URL" -o "$WORK/source.tar.gz"
gzip -t "$WORK/source.tar.gz"
tar -tzf "$WORK/source.tar.gz" > "$OUT/archive-files.txt"
tar -xzf "$WORK/source.tar.gz" -C "$WORK"

{
  echo "TP-Link TL-WR840N(ES) V6.20 GPL source audit"
  echo "Source URL: $URL"
  echo "Archive SHA256:"
  sha256sum "$WORK/source.tar.gz"
  echo
  echo "Archive size:"
  du -h "$WORK/source.tar.gz"
  echo
  echo "Likely build and board metadata files:"
  find "$WORK" -type f \( -iname 'Makefile' -o -iname '*.mk' -o -iname '*config*' -o -iname '*partition*' -o -iname '*board*' \) | sed -n '1,250p'
  echo
  echo "Hardware/source identifiers (first 600 matches):"
  grep -RInaE 'WR840N|MT7628|MT7620|QCA9533|MTK|MediaTek|flash|partition|0x0840|V6\.20|V6\.2|4MB|8MB|16MB|32MB|64MB' "$WORK" \
    --exclude='*.o' --exclude='*.a' --exclude='*.so' --exclude='*.bin' --exclude='*.img' \
    2>/dev/null | sed -n '1,600p' || true
} > "$OUT/hardware-audit.txt"

echo "GPL source downloaded and archive integrity verified."
echo "This audit is evidence gathering only; it does not authorize a flashable image."
