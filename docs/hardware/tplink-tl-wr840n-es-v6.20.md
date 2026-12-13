# TP-Link TL-WR840N(ES) Ver: 6.20 — compatibility investigation

## Decision

**BLOCKED — no flashable image is produced by OpenWrt-Lite for this exact device.**

The community repository [geekobiloba/tl-wr840nv6.x_openwrt_builder](https://github.com/geekobiloba/tl-wr840nv6.x_openwrt_builder) states that it wraps [IcedShake/openwrt-19.07-tl-wr840n-v6.x](https://github.com/IcedShake/openwrt-19.07-tl-wr840n-v6.x). Its published README says it was tested only on a V6.2 router and provides separate instructions for V6.1/V6.0. It does not document or validate the TL-WR840N(ES) Ver: 6.20.

The source port is based on OpenWrt 19.07 and the upstream repository is archived. A successful compile would only prove that the toolchain produced files; it would not prove the firmware's board ID, image header, flash layout, radio calibration offsets, or regional compatibility.

## Why ES V6.20 is blocked

The related community project refers to a V6.20 EU variant, while this physical router is labelled ES V6.20. Region-specific vendor images and board identifiers must not be assumed interchangeable. No verified ES-specific image format, partition map, calibration preservation procedure, or tested recovery procedure has been established in this project.

## CI behavior

- The router is recorded in `configs/unsupported/tplink_tl_wr840n_es_v6_20.json`.
- The normal build matrix only discovers `configs/*.config`; unsupported records are outside that path.
- The compatibility-audit job asserts that this record remains `build: false` and rejects WR840N/WR850N configs from the release matrix.
- No factory, sysupgrade, or `.img` firmware for this device may be published until exact ES V6.20 compatibility is independently demonstrated.

## Evidence needed to reconsider

1. A source port or upstream device profile explicitly matching TL-WR840N(ES) Ver: 6.20.
2. Board identity and flash layout confirmed against this exact hardware.
3. Correct vendor-compatible factory image header and upgrade path.
4. Verified handling of radio calibration data.
5. A documented recovery method tested on the same hardware revision.
6. Successful boot and functional tests on a physical ES V6.20 unit.

Until all items are satisfied, do not flash images for V6.2, EU V6.20, V4, or any other regional/revision variant.
