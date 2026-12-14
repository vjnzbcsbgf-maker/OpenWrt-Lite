#!/usr/bin/env python3
"""Build a fail-closed WR840N V6.20 TFTP image from factory.bin."""
from pathlib import Path
import hashlib, struct, sys

if len(sys.argv) != 3:
    raise SystemExit(f"usage: {sys.argv[0]} FACTORY OUTPUT_TFTP")
source, output = map(Path, sys.argv[1:])
data = source.read_bytes()
if len(data) > 3968 * 1024:
    raise SystemExit(f"factory exceeds 3968 KiB: {len(data)} bytes")
if len(data) < 0x100:
    raise SystemExit("factory image is too short")
checks = ((0x00, 3, "header version"), (0x34, 0x08400006, "HWID"),
          (0x38, 0x1, "HWREV"), (0x3c, 0x7, "HWREVADD"))
for offset, expected, label in checks:
    got = struct.unpack_from(">I", data, offset)[0]
    if got != expected:
        raise SystemExit(f"unexpected {label}: 0x{got:x}, expected 0x{expected:x}")
fw_length = struct.unpack_from(">I", data, 0x70)[0]
if fw_length > len(data):
    raise SystemExit(f"fw_length 0x{fw_length:x} exceeds factory size 0x{len(data):x}")
result = b"\0" * 0x10000 + data
if len(result) > 4 * 1024 * 1024:
    raise SystemExit(f"TFTP image exceeds 4 MiB: {len(result)} bytes")
output.write_bytes(result)
print(f"factory_size={len(data)}")
print(f"tftp_size={len(result)}")
print(f"sha256={hashlib.sha256(result).hexdigest()}")
