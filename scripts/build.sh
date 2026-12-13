#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
UPSTREAM_URL="${OPENWRT_UPSTREAM_URL:-https://github.com/openwrt/openwrt.git}"
UPSTREAM_BRANCH="${OPENWRT_BRANCH:-openwrt-25.12}"
DEVICE_CONFIG="${DEVICE_CONFIG:-}"
JOBS="${JOBS:-$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 2)}"
WORK_DIR="${OPENWRT_WORK_DIR:-$ROOT_DIR/openwrt}"

if [[ -z "$DEVICE_CONFIG" ]]; then
  echo "Usage: DEVICE_CONFIG=configs/<device>.config $0" >&2
  exit 2
fi
if [[ "$DEVICE_CONFIG" != /* ]]; then DEVICE_CONFIG="$ROOT_DIR/$DEVICE_CONFIG"; fi
if [[ ! -f "$DEVICE_CONFIG" ]]; then
  echo "Device config not found: $DEVICE_CONFIG" >&2
  exit 2
fi
if [[ ! -f "$ROOT_DIR/profiles/full-lite.config" ]]; then
  echo "Missing Full Lite profile fragment." >&2
  exit 2
fi
if [[ -e "$WORK_DIR" ]]; then
  echo "Refusing to overwrite existing work directory: $WORK_DIR" >&2
  echo "Remove it manually or set OPENWRT_WORK_DIR to a new path." >&2
  exit 2
fi

git clone --depth 1 --branch "$UPSTREAM_BRANCH" "$UPSTREAM_URL" "$WORK_DIR"
cp "$DEVICE_CONFIG" "$WORK_DIR/.config"
printf '\n# OpenWrt-Lite Full Lite profile\n' >> "$WORK_DIR/.config"
cat "$ROOT_DIR/profiles/full-lite.config" >> "$WORK_DIR/.config"

make -C "$WORK_DIR" defconfig
make -C "$WORK_DIR" download -j"$JOBS"
make -C "$WORK_DIR" -j"$JOBS" \
  || { echo "Build failed. Retry with: make -C \"$WORK_DIR\" -j1 V=s" >&2; exit 1; }

echo
echo "Build complete. Images:"
find "$WORK_DIR/bin/targets" -maxdepth 3 -type f \( -name '*.bin' -o -name '*.img' -o -name '*.itb' -o -name '*.manifest' \) -print
