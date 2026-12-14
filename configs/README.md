# Device configurations

The workflow builds every `configs/*.config` file independently. These are **candidate build profiles**, not a claim that OpenWrt-Lite has been validated on physical hardware.

## Candidate profiles in this repository

| Device | OpenWrt target | Profile status |
|---|---|---|
| TP-Link Archer A7 v5 | ath79/generic | Build profile added; hardware validation pending |
| TP-Link Archer C7 v4 | ath79/generic | Build profile added; hardware validation pending |
| GL.iNet GL-MT300N-V2 | ramips/mt76x8 | Build profile added; hardware validation pending |
| Xiaomi Mi Router 4A Gigabit Edition v2 | ramips/mt7621 | Build profile added; hardware validation pending |
| Generic x86-64 | x86/64 | PC/server/VM only; not a universal router image |

## Requested device: TP-Link TL-WR840N(ES) V6.20

**Blocked for normal releases: no validated firmware image is released for this exact hardware/region variant. A separate manual 25.12.6 lab workflow may produce artifacts only after fail-closed size/header checks.** The community builder at [geekobiloba/tl-wr840nv6.x_openwrt_builder](https://github.com/geekobiloba/tl-wr840nv6.x_openwrt_builder) delegates to [IcedShake/openwrt-19.07-tl-wr840n-v6.x](https://github.com/IcedShake/openwrt-19.07-tl-wr840n-v6.x). Its README says the builder was tested only on V6.2 and documents V6.0/V6.1/V6.2 workflows; it does not establish support for the **TL-WR840N(ES) Ver: 6.20**. The related community source is OpenWrt 19.07 and the original repository is archived.

A V6.20 EU image is not proof of compatibility with the ES regional variant. We have not verified an ES-specific board identity, vendor image header/HWID, flash partition map, radio calibration handling, or a reliable recovery path. The machine-readable block record is `configs/unsupported/tplink_tl_wr840n_es_v6_20.json`.

**Do not flash** an image built for V6.2, V6.20 EU, V4, or another region into the ES V6.20 router. The CI compatibility gate explicitly checks that this device remains excluded from `configs/*.config` and therefore from normal release artifacts. The separate workflow `.github/workflows/wr840n-es-v6-25-12-experimental.yml` is deliberately manual, omits LuCI, and labels any output experimental. A compile success alone would not prove hardware compatibility.

## Requested device: TP-Link TL-WR850N v3

**Included in the device compatibility matrix, but deliberately excluded from compilation.** The v3 hardware is reported as a 4 MB flash / 32 MB RAM variant. OpenWrt's current general guidance sets 8 MB flash and 64 MB RAM as minimum requirements, and the device notes report that the v3 revision cannot be supported. It is not interchangeable with v1/v2. Its machine-readable block record is `configs/unsupported/tplink_tl_wr850n_v3.json`.

## Adding a device safely

A valid configuration must come from the matching OpenWrt target/subtarget and select the exact device profile. Preserve the hardware's required flash layout, image type, Ethernet switch, wireless chipset and calibration handling.

1. Check the exact model and hardware revision in the OpenWrt Table of Hardware and Firmware Selector.
2. Confirm that the exact device profile exists in the selected upstream branch.
3. Start with the upstream device profile; do not copy a config from a similar-looking model.
4. Build the unmodified upstream configuration first.
5. Apply the Full Lite fragment and compare image size, boot, RAM use, Wi-Fi, Ethernet, VLAN, IPv6, firewall, QoS and recovery behavior.
6. Mark the device validated only after testing on that exact hardware revision.

No device is officially supported by OpenWrt-Lite until its image has been built and tested on the matching hardware. Never flash a candidate build solely because it compiled.
