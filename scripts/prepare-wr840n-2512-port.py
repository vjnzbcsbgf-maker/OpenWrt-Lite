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
  SOC := mt7628an
  IMAGE_SIZE := 3968k
  DEVICE_MODEL := TL-WR840N
  DEVICE_VARIANT := v6.20 ES (experimental)
  TPLINK_FLASHLAYOUT := 4Mmtk
  TPLINK_HWID := 0x08400006
  TPLINK_HWREV := 0x1
  TPLINK_HWREVADD := 0x7
  TPLINK_HVERSION := 3
  IMAGES := sysupgrade.bin factory.bin
  IMAGE/factory.bin := tplink-v2-image -e
  IMAGE/sysupgrade.bin := tplink-v2-image -s -e | check-size | append-metadata
  IMAGE/tftp-recovery.bin := pad-extra 64k | $$(IMAGE/factory.bin)
  SUPPORTED_DEVICES += tl-wr840n-v6-20
  DEFAULT := n
endef
TARGET_DEVICES += tplink_tl-wr840n-v6-20
'''
path.write_text(text.replace(needle, needle + profile, 1))
template = Path(__file__).with_name("mt7628an_tplink_tl-wr840n-v6-20.dts")
if not template.is_file():
    raise SystemExit(f"missing DTS template: {template}")
dts = root / "target/linux/ramips/dts/mt7628an_tplink_tl-wr840n-v6-20.dts"
dts.write_bytes(template.read_bytes())

network = root / "target/linux/ramips/mt76x8/base-files/etc/board.d/02_network"
network_text = network.read_text()
anchor = "\ttplink,tl-wr840n-v5|\\\n"
if anchor not in network_text:
    raise SystemExit("network switch anchor not found")
network_text = network_text.replace(anchor, anchor + "\ttplink,tl-wr840n-v6-20|\\\n", 1)
if network_text.count(anchor) < 1:
    raise SystemExit("network MAC anchor not found")
pos = network_text.rfind(anchor)
network_text = network_text[:pos] + network_text[pos:].replace(anchor, anchor + "\ttplink,tl-wr840n-v6-20|\\\n", 1)
network.write_text(network_text)
print(f"patched={path}")
print(f"patched={dts}")
print(f"patched={network}")
print("profile=tplink_tl-wr840n-v6-20")
print("warning=regional ES compatibility and runtime support remain unverified")
