#!/usr/bin/env python3
"""Strict validation for the pinned community WR840N V6 TFTP image."""
from pathlib import Path
import hashlib
import struct
import sys

if len(sys.argv) not in (2, 3):
    raise SystemExit(f"usage: {sys.argv[0]} TFTP_IMAGE [opkg-no-upnp]")

path = Path(sys.argv[1])
data = path.read_bytes()
MAX_FLASH = 4 * 1024 * 1024
PREFIX = 64 * 1024
if len(data) <= PREFIX:
    raise SystemExit("TFTP image is shorter than the 64 KiB recovery prefix")
if len(data) > MAX_FLASH:
    raise SystemExit(f"TFTP image exceeds 4 MiB: {len(data)} bytes")
if data[:PREFIX] != b"\0" * PREFIX:
    raise SystemExit("TFTP image does not begin with exactly 64 KiB of zero bytes")

base = PREFIX
if len(data) < base + 0x90:
    raise SystemExit("TFTP payload is too short for the TP-Link header")
if struct.unpack_from("<I", data, base)[0] != 3:
    got = struct.unpack_from("<I", data, base)[0]
    raise SystemExit(f"header_version=0x{got:x}, expected 0x3")

checks = {
    "HWID": (0x34, 0x08400006),
    "HWREV": (0x38, 0x1),
    "HWREVADD": (0x3C, 0x7),
}
for name, (offset, expected) in checks.items():
    got = struct.unpack_from(">I", data, base + offset)[0]
    if got != expected:
        raise SystemExit(f"{name}=0x{got:x}, expected 0x{expected:x}")

fw_length = struct.unpack_from(">I", data, base + 0x70)[0]
payload_size = len(data) - PREFIX
if fw_length == 0 or fw_length > payload_size:
    raise SystemExit(
        f"firmware length 0x{fw_length:x} is invalid for payload size 0x{payload_size:x}"
    )

print(f"file={path}")
print(f"tftp_size={len(data)} payload_size={payload_size} fw_length=0x{fw_length:x}")
print(f"sha256={hashlib.sha256(data).hexdigest()}")
print("header=version3 HWID=0x08400006 HWREV=0x1 HWREVADD=0x7")
if len(sys.argv) == 3 and sys.argv[2] == "opkg-no-upnp":
    print("features=LuCI firewall PPPoE Wi-Fi DHCP SSH opkg; UPnP removed")
else:
    print("features=LuCI firewall PPPoE UPnP community-optimized-OpenWrt-21.02")
print("status=SIZE_HEADER_PREFIX_CHECKS_PASSED; PHYSICAL_ES_COMPATIBILITY_UNVERIFIED")
