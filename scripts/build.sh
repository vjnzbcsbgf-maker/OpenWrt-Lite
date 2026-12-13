#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
UPSTREAM_URL="${OPENWRT_UPSTREAM_URL:-https://github.com/openwrt/openwrt.git}"
UPSTREAM_BRANCH="${OPENWRT_BRANCH:-openwrt-25.12}"
DEVICE_CONFIG="${DEVICE_CONFIG:-}"
WORK_DIR="${OPENWRT_WORK_DIR:-$ROOT_DIR/openwrt}"

# Avoid exhausting RAM on small build hosts: default to one job per 2 GiB,
# bounded by the available CPU count. Explicit JOBS always takes precedence.
CPU_COUNT="$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 2)"
if [[ -r /proc/meminfo ]]; then
  MEM_KIB="$(awk '/MemAvailable:/ {print $2; exit}' /proc/meminfo)"
  MEM_JOBS="$(( MEM_KIB / 2097152 ))"
  (( MEM_JOBS < 1 )) && MEM_JOBS=1
else
  MEM_JOBS=2
fi
JOBS="${JOBS:-$(( CPU_COUNT < MEM_JOBS ? CPU_COUNT : MEM_JOBS ))}"
USE_CCACHE="${USE_CCACHE:-auto}"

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
if ! [[ "$JOBS" =~ ^[1-9][0-9]*$ ]]; then
  echo "JOBS must be a positive integer." >&2
  exit 2
fi
if [[ -e "$WORK_DIR" ]]; then
  echo "Refusing to overwrite existing work directory: $WORK_DIR" >&2
  echo "Remove it manually or set OPENWRT_WORK_DIR to a new path." >&2
  exit 2
fi

git clone --depth 1 --branch "$UPSTREAM_BRANCH" "$UPSTREAM_URL" "$WORK_DIR"
UPSTREAM_COMMIT="$(git -C "$WORK_DIR" rev-parse HEAD)"
cp "$DEVICE_CONFIG" "$WORK_DIR/.config"
printf '\n# OpenWrt-Lite Full Lite profile\n' >> "$WORK_DIR/.config"
cat "$ROOT_DIR/profiles/full-lite.config" >> "$WORK_DIR/.config"

if [[ "$USE_CCACHE" == "1" || ( "$USE_CCACHE" == "auto" && -x "$(command -v ccache 2>/dev/null || true)" ) ]]; then
  if ! command -v ccache >/dev/null 2>&1; then
    echo "USE_CCACHE=1 requested, but ccache is not installed." >&2
    exit 2
  fi
  export CCACHE_DIR="${CCACHE_DIR:-$HOME/.cache/openwrt-ccache}"
  mkdir -p "$CCACHE_DIR"
  printf '\n# Reuse compiler outputs without changing firmware features\nCONFIG_CCACHE=y\n' >> "$WORK_DIR/.config"
  echo "Compiler cache enabled: $CCACHE_DIR"
else
  echo "Compiler cache disabled (install ccache or set USE_CCACHE=1 to enable)."
fi

echo "Build parallelism: $JOBS job(s)"
make -C "$WORK_DIR" defconfig
make -C "$WORK_DIR" download -j"$JOBS"
make -C "$WORK_DIR" -j"$JOBS" V=s \
  || { echo "Build failed. Retry with: make -C \"$WORK_DIR\" -j1 V=s" >&2; exit 1; }

echo
echo "Build complete. Upstream commit: $UPSTREAM_COMMIT"
echo "Images:"
find "$WORK_DIR/bin/targets" -maxdepth 3 -type f \( -name '*.bin' -o -name '*.img' -o -name '*.itb' -o -name '*.manifest' \) -print
