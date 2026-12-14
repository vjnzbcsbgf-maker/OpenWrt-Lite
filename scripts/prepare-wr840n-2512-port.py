#!/usr/bin/env python3
"""Inject the experimental WR840N V6.20 profile into OpenWrt 25.12.6.

This is intentionally not part of upstream OpenWrt: the exact ES regional
compatibility is unverified. CI must run the independent image validator.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit(f"usage: {sys.argv[0]} OPENWRT_CHECKOUT")
root = Path(sys.argv[1])
path = root / "target/linux/ramips/image/mt76x8.mk"
text = path.read_text()
name = "tplink_tl-wr840n-v6-20"
if f"define Device/{name}" in text:
    raise SystemExit("experimental profile already exists")
needle = "TARGET_DEVICES += tplink_tl-wr840n-v5\n"
if needle not in text:
    raise SystemExit("upstream v5 anchor not found; refuse to patch unknown source")
profile = r'''

define Device/tplink_tl-wr840n-v6-20
  $(Device/tplink-v2)
  IMAGE_SIZE := 3968k
  DEVICE_MODEL := TL-WR840N
  DEVICE_VARIANT := v6.20 ES (experimental)
  TPLINK_FLASHLAYOUT := 4Mmtk
  TPLINK_HWID := 0x08400006
  TPLINK_HWREV := 0x1
  TPLINK_HWREVADD := 0x7
  TPLINK_HVERSION := 3
  IMAGES := factory.bin tftp-recovery.bin
  IMAGE/tftp-recovery.bin := pad-extra 64k | $$(IMAGE/factory.bin)
  SUPPORTED_DEVICES += tl-wr840n-v6-20
  DEFAULT := n
endef
TARGET_DEVICES += tplink_tl-wr840n-v6-20
'''
path.write_text(text.replace(needle, needle + profile, 1))
print(f"patched={path}")
print("profile=tplink_tl-wr840n-v6-20")
print("warning=regional ES compatibility and runtime support remain unverified")
