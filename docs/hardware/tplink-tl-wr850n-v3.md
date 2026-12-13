# TP-Link TL-WR850N v3 — source-port investigation

## Current finding

OpenWrt 25.12 has a device definition and DTS for TL-WR850N v2, not v3. The v2 definition is explicitly an 8 MiB flash layout (IMAGE_SIZE 7808k, TPLINK_FLASHLAYOUT 8Mmtk) and must not be copied as a v3 profile.

Independent hardware records report the v3 as:
- SoC family: MediaTek MT7628N/MT7628NN (reported; verify on the actual board)
- SPI NOR: Winbond W25Q32JVSIQ, 4 MiB (reported)
- RAM: Zentel A3S56D40GTP-50L, 32 MiB (reported)

A community report says an old OpenWrt 19.07 build was used on a TL-WR850N v3 in access-point mode. That is historical evidence only: it is not a maintained current upstream target, not a current security baseline, and does not provide enough verified board data to reproduce a safe image.

## Why this is not a simple config change

A correct port needs the exact v3 SoC and board identity; SPI flash partition map; MAC and radio EEPROM/calibration offsets; Ethernet switch and port mapping; TP-Link factory image header and hardware ID/revision rules; and bootloader recovery behavior.

The v2 DTS references an 8 MiB include and a v2-specific factory layout. Reusing it for a 4 MiB v3 board could overwrite calibration or boot data.

## Build strategy

- Keep v3 outside the normal release matrix until the board map is verified.
- Create a separate experimental source-port branch once original firmware and board data are available.
- Start with the smallest bootable ramips/mt76x8 system and verify serial boot, Ethernet, Wi-Fi calibration, MAC addresses, flash partitions and recovery.
- Run static image-layout checks and QEMU tests where meaningful. QEMU cannot validate the MT7628 SoC, SPI flash wiring, switch, radio calibration or RF behavior.
- Do not label it supported until the exact v3 hardware boots and passes tests.

## Feature and resource reality

4 MiB flash and 32 MiB RAM cannot reasonably host the full modern OpenWrt feature set. A current feature-preserving Full Lite build and a functional legacy 4/32 port are conflicting goals. Any v3 port must be explicitly described as a minimal legacy experiment, not as the same full-featured firmware built for larger routers.

## References

- OpenWrt TL-WR850N v2 device page: https://openwrt.org/toh/tp-link/tl-wr850n_v2
- OpenWrt 25.12 v2 DTS: https://github.com/openwrt/openwrt/blob/openwrt-25.12/target/linux/ramips/dts/mt7628an_tplink_tl-wr850n-v2.dts
- OpenWrt 25.12 image definitions: https://github.com/openwrt/openwrt/blob/openwrt-25.12/target/linux/ramips/image/mt76x8.mk
- Historical v2 support patch: https://lists.infradead.org/pipermail/lede-commits/2020-August/007678.html
