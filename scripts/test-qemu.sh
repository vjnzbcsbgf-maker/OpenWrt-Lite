#!/usr/bin/env bash
set -Eeuo pipefail

IMAGE="${1:-}"
TIMEOUT_SECONDS="${QEMU_TIMEOUT_SECONDS:-90}"
if [[ -z "$IMAGE" || ! -f "$IMAGE" ]]; then
  echo "Usage: $0 <openwrt-x86-64-combined-ext4.img[.gz]>" >&2
  exit 2
fi
for bin in qemu-system-x86_64 timeout; do
  command -v "$bin" >/dev/null 2>&1 || { echo "Missing dependency: $bin" >&2; exit 2; }
done

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
DISK="$IMAGE"
if [[ "$IMAGE" == *.gz ]]; then
  DISK="$TMP/openwrt.img"
  gzip -dc "$IMAGE" > "$DISK"
fi

echo "Booting $IMAGE in QEMU (512 MiB RAM, user-mode networking)..."
set +e
timeout --signal=TERM "$TIMEOUT_SECONDS" qemu-system-x86_64 \
  -machine accel=tcg \
  -cpu max \
  -m 512 \
  -drive "file=$DISK,format=raw,if=virtio" \
  -nic user,model=virtio-net-pci \
  -boot order=c \
  -display none \
  -monitor none \
  -serial "file:$TMP/serial.log" \
  -no-reboot
QEMU_STATUS=$?
set -e

cat "$TMP/serial.log" || true
if grep -Eqi 'procd: - init complete -|init: - preinit -' "$TMP/serial.log"; then
  echo "QEMU_SMOKE_TEST=PASS (OpenWrt reached init/preinit)"
  exit 0
fi

echo "QEMU_SMOKE_TEST=FAIL (no OpenWrt init marker; QEMU exit=$QEMU_STATUS)" >&2
exit 1
