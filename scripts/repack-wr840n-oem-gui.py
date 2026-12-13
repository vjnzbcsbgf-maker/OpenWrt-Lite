#!/usr/bin/env python3
"""Repack the existing WR840N v6.2 OpenWrt payload into the OEM V6.20 layout.

This is deliberately not a header-only patch: it preserves the official OEM
bootloader region and moves the existing kernel/rootfs payload as a block.
The resulting image is experimental and must be tested on the exact device.
"""
import hashlib
import struct
import sys
from pathlib import Path

if len(sys.argv) != 4:
    raise SystemExit(f"usage: {sys.argv[0]} SOURCE_FACTORY OEM_BIN OUTPUT_BIN")

source_path, oem_path, output_path = map(Path, sys.argv[1:])
src = source_path.read_bytes()
out = bytearray(oem_path.read_bytes())

OEM_SIZE = 0x3E0200
SOURCE_SIZE = 0x3D0000
HEADER_SIZE = 0x200
OEM_KERNEL_OFFSET = 0x10400
SHIFT = OEM_KERNEL_OFFSET - HEADER_SIZE

if len(src) != SOURCE_SIZE:
    raise SystemExit(f"unexpected source size: 0x{len(src):x}, expected 0x{SOURCE_SIZE:x}")
if len(out) != OEM_SIZE:
    raise SystemExit(f"unexpected OEM size: 0x{len(out):x}, expected 0x{OEM_SIZE:x}")

hwid = struct.unpack_from(">I", src, 0x34)[0]
hwrev = struct.unpack_from(">I", src, 0x38)[0]
if (hwid, hwrev) != (0x08400006, 0x1):
    raise SystemExit(f"unexpected source identity: HWID=0x{hwid:x} HWREV=0x{hwrev:x}")

kernel_len = struct.unpack_from(">I", src, 0x78)[0]
rootfs_ofs = struct.unpack_from(">I", src, 0x7C)[0]
rootfs_len = struct.unpack_from(">I", src, 0x80)[0]
new_rootfs_ofs = rootfs_ofs + SHIFT
if OEM_KERNEL_OFFSET + kernel_len > new_rootfs_ofs:
    raise SystemExit("kernel overlaps the shifted rootfs")
if new_rootfs_ofs + rootfs_len > len(out):
    raise SystemExit("shifted payload exceeds OEM image size")

# The OEM image already contains the official bootloader and its padding in
# [0x200, 0x10400). Copy the OpenWrt kernel/rootfs/padding after that region.
out[OEM_KERNEL_OFFSET:] = src[HEADER_SIZE:]

# Keep the OEM header's identity/version fields, but describe the moved
# OpenWrt regions and the OEM bootloader that is actually present.
struct.pack_into(">I", out, 0x3C, 0x7)          # HWREVADD, EU/ES V6.20
struct.pack_into(">I", out, 0x70, len(out))   # total image length
struct.pack_into(">I", out, 0x74, OEM_KERNEL_OFFSET)
struct.pack_into(">I", out, 0x78, kernel_len)
struct.pack_into(">I", out, 0x7C, new_rootfs_ofs)
struct.pack_into(">I", out, 0x80, rootfs_len)
struct.pack_into(">I", out, 0x84, 0)
struct.pack_into(">I", out, 0x88, 0xFFFC)       # OEM up_boot bootloader length

# mktplinkfw2's boot-image salt, then MD5 over the complete image.
out[0x40:0x50] = bytes.fromhex("8cef335fd5c5cefaa c9c28dab2e90f42".replace(" ", ""))
out[0x40:0x50] = hashlib.md5(out).digest()
output_path.write_bytes(out)

print(f"output={output_path} size={len(out)}")
print(f"HWID=0x{struct.unpack_from('>I', out, 0x34)[0]:08x} HWREV=0x{struct.unpack_from('>I', out, 0x38)[0]:x} HWREVADD=0x{struct.unpack_from('>I', out, 0x3c)[0]:x}")
print(f"kernel_ofs=0x{OEM_KERNEL_OFFSET:x} kernel_len=0x{kernel_len:x}")
print(f"rootfs_ofs=0x{new_rootfs_ofs:x} rootfs_len=0x{rootfs_len:x}")
print(f"boot_len=0x{struct.unpack_from('>I', out, 0x88)[0]:x}")
print(f"md5sum1={out[0x40:0x50].hex()}")
print(f"sha256={hashlib.sha256(out).hexdigest()}")
