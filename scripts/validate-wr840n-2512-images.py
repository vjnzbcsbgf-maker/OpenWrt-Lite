#!/usr/bin/env python3
"""Fail-closed validation for the experimental WR840N 25.12.6 images."""
from pathlib import Path
import hashlib, struct, sys

if len(sys.argv) != 3:
    raise SystemExit(f"usage: {sys.argv[0]} FACTORY TFTP")
factory, tftp = map(lambda x: Path(x).read_bytes(), sys.argv[1:])
MAX_FLASH = 4 * 1024 * 1024
MAX_FACTORY = 3968 * 1024
PREFIX = 64 * 1024
if len(factory) > MAX_FACTORY:
    raise SystemExit(f"factory exceeds 3968 KiB: {len(factory)} bytes")
if len(tftp) > MAX_FLASH:
    raise SystemExit(f"tftp exceeds 4 MiB: {len(tftp)} bytes")
if len(tftp) != PREFIX + len(factory):
    raise SystemExit("tftp is not exactly 64 KiB prefix + factory")
if tftp[:PREFIX] != b"\0" * PREFIX:
    raise SystemExit("tftp prefix is not 64 KiB of zero bytes")
if tftp[PREFIX:] != factory:
    raise SystemExit("tftp payload differs from factory image")
for label, data, base in (("factory", factory, 0), ("tftp", tftp, PREFIX)):
    if len(data) < base + 0x90:
        raise SystemExit(f"{label} is too short for TP-Link header")
    if struct.unpack_from(">I", data, base)[0] != 3:
        raise SystemExit(f"{label}: unexpected header version")
    checks = {
        "HWID": (0x34, 0x08400006),
        "HWREV": (0x38, 0x1),
        "HWREVADD": (0x3c, 0x7),
    }
    for name, (offset, expected) in checks.items():
        got = struct.unpack_from(">I", data, base + offset)[0]
        if got != expected:
            raise SystemExit(f"{label}: {name}=0x{got:x}, expected 0x{expected:x}")
    fw_length = struct.unpack_from(">I", data, base + 0x70)[0]
    if fw_length > len(factory):
        raise SystemExit(f"{label}: fw_length 0x{fw_length:x} exceeds factory size")
print(f"factory_size={len(factory)} sha256={hashlib.sha256(factory).hexdigest()}")
print(f"tftp_size={len(tftp)} sha256={hashlib.sha256(tftp).hexdigest()}")
print("header=version3 HWID=0x08400006 HWREV=0x1 HWREVADD=0x7")
print("status=SIZE_AND_FORMAT_CHECKS_PASSED; PHYSICAL_ES_COMPATIBILITY_UNVERIFIED")
