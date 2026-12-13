#!/usr/bin/env bash
set -Eeuo pipefail

OUT="${1:-artifacts/wr850n-v3-source-audit}"
WORK="${RUNNER_TEMP:-/tmp}/wr850n-v3-audit"
GPL_URL="https://static.tp-link.com/upload/gpl-code/2026/202602/20260210/WR850NV3_GPL.tar"
FW_URL="https://static.tp-link.com/upload/firmware/2025/202512/20251218/TL-WR850N%28US%29_V3_3.16.0.zip"

mkdir -p "$OUT" "$WORK/gpl" "$WORK/firmware"
: > "$OUT/source-audit.txt"

fetch() {
  local url="$1" dest="$2"
  curl --fail --location --retry 5 --retry-all-errors --connect-timeout 20 --max-time 900 "$url" -o "$dest"
  test -s "$dest"
  sha256sum "$dest"
}

{
  echo "TL-WR850N V3 source and stock firmware audit"
  date -u
  echo
  echo "== Official GPL source archive =="
  fetch "$GPL_URL" "$WORK/WR850NV3_GPL.tar"
  echo
  echo "== GPL archive inventory =="
  tar -tf "$WORK/WR850NV3_GPL.tar" | tee "$OUT/gpl-file-list.txt" | sed -n '1,500p'
  tar -xf "$WORK/WR850NV3_GPL.tar" -C "$WORK/gpl"
  echo
  echo "== Build metadata and board references =="
  find "$WORK/gpl" -type f \( -iname 'readme*' -o -iname 'makefile' -o -iname '*config*' -o -iname '*.dts' -o -iname '*.dtsi' -o -iname '*board*' \) -print | head -n 500
  grep -RInaE 'MT7628|MT7628N|MT7628NN|WR850N|2050501508|W25Q32|partition|mtd|factory|EEPROM|calibration' "$WORK/gpl" \
    --exclude='*.o' --exclude='*.a' --exclude='*.so' --exclude='*.bin' 2>/dev/null | sed -n '1,1200p' || true
  echo
  echo "== Official V3 stock firmware =="
  fetch "$FW_URL" "$WORK/TL-WR850N-V3-stock.zip"
  unzip -l "$WORK/TL-WR850N-V3-stock.zip" | tee "$OUT/stock-zip-list.txt"
  unzip -oq "$WORK/TL-WR850N-V3-stock.zip" -d "$WORK/firmware"
  find "$WORK/firmware" -type f -maxdepth 3 -print -exec file {} \; | tee "$OUT/stock-file-types.txt"
  echo
  echo "== Firmware strings: hardware identifiers and layout clues =="
  while IFS= read -r -d '' f; do
    strings -a "$f" 2>/dev/null | grep -Ei 'WR850N|MT7628|2050501508|W25Q32|mtd|partition|factory|eeprom|bootloader|hardware.?id|hw.?rev' | sed -n '1,500p' || true
  done < <(find "$WORK/firmware" -type f -print0)
} 2>&1 | tee -a "$OUT/source-audit.txt"

echo "Audit complete: $OUT"
