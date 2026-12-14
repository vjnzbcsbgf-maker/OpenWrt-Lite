#!/usr/bin/env python3
"""Create the TL-WR840N v6.2 TFTP recovery image from factory.bin."""
import hashlib
import struct
import sys
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit(f"usage: {sys.argv[0]} SOURCE_FACTORY OUTPUT_TP_RECOVERY_BIN")
source, output = map(Path, sys.argv[1:])
data = source.read_bytes()
if len(data) != 0x3D0000:
    raise SystemExit(f"unexpected factory size: 0x{len(data):x}, expected 0x3d0000")
if struct.unpack_from(">I", data, 0x34)[0] != 0x08400006:
    raise SystemExit("unexpected HWID")
if struct.unpack_from(">I", data, 0x38)[0] != 0x1:
    raise SystemExit("unexpected HWREV")
if struct.unpack_from(">I", data, 0x3C)[0] != 0x7:
    raise SystemExit("unexpected HWREVADD; refusing to create recovery image")
# OpenWrt's image pipeline uses pad-extra before factory.bin here:
# prepend one zero-filled 64 KiB block; the TP-Link recovery loader expects
# the firmware header at offset 0x10000.
output.write_bytes(bytes(0x10000) + data)
result = output.read_bytes()
print(f"output={output} size={len(result)}")
print(f"name={output.name}")
print(f"sha256={hashlib.sha256(result).hexdigest()}")
