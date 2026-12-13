# TL-WR850N V3 — vendor source acquisition and port plan

## New source lead

TP-Link's official support page for **TL-WR850N V3** exposes a GPL source archive named `WR850NV3_GPL.tar`:

- Product page: https://www.tp-link.com/ae/support/download/tl-wr850n/v3/
- Archive URL: https://static.tp-link.com/upload/gpl-code/2026/202602/20260210/WR850NV3_GPL.tar

This is a materially better starting point than inferring the board from the TL-WR850N v2. The archive has not yet been downloaded or inspected in this repository, so its kernel version, target tree, patches, config and buildability remain unverified.

TP-Link also publishes stock V3 firmware on its regional download page. The exact regional/hardware variant must match the physical router before using it as a reference:
- https://www.tp-link.com/in/support/download/tl-wr850n/v3/

## Current hardware evidence

Independent hardware records identify the V3 board as:
- Board ID: `2050501508`
- SPI NOR: Winbond `W25Q32JVSIQ`, 4 MiB
- RAM: Zentel `A3S56D40GTP-50L`
- SoC family: MT7628; exact silicon/board revision still needs confirmation against the GPL source and stock firmware.

Do not use the TL-WR850N v2 image definition. Its 8 MiB flash map is incompatible with the reported V3 4 MiB flash.

## Work sequence

1. Download and inspect the official GPL archive; record its SHA-256, directory tree, kernel version, board files, flash map, image packer and toolchain.
2. Obtain the exact stock V3 firmware for the router's region and hardware subrevision; inspect its header, partitions and embedded board data.
3. Compare GPL board configuration, stock firmware and physical board identity. Determine exact flash partition boundaries, factory data/calibration offsets, MAC handling, Ethernet switch mapping and TP-Link image header/HWID.
4. Only then write a V3-specific DTS/image recipe and a minimal configuration.
5. Build in CI; run image-size, partition-overlap, header and reproducibility checks. QEMU can validate generic userspace/kernel behavior but cannot validate MT7628 hardware, RF calibration or the physical flash layout.
6. Do not publish a flashable artifact until the exact hardware has been boot-tested and recovery has been verified.

## Resource constraint

The reported 4 MiB flash / 32 MiB RAM cannot accommodate the project's normal full-featured profile. Any viable result would be a separate, minimal legacy build with a deliberately reduced package set. Do not call it Full Lite or imply that all router functions/packages are preserved.

## Status

**Source lead found; source archive not yet inspected; no firmware image built.** This branch is intentionally a source-port investigation, not a flash-ready firmware release.
