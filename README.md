# OpenWrt-Lite

**Full Lite** is a downstream OpenWrt build project focused on reducing firmware footprint and idle resource use without deliberately removing OpenWrt functionality.

It keeps the upstream package ecosystem and makes services selectable as packages. The default profile preserves the normal management and networking stack; optional services remain installable instead of being permanently deleted.

> **Project status:** early development. Candidate build profiles are present, but no OpenWrt-Lite image has yet been built and validated on physical hardware. Always verify exact device revision and image compatibility before flashing.

## Hardware priority: TP-Link TL-WR850N v3

The TL-WR850N v3 is tracked in configs/unsupported/tplink_tl_wr850n_v3.json and audited by CI, but remains outside the normal firmware matrix. Research reports MT7628-family silicon, 4 MiB SPI NOR and 32 MiB RAM; these details still require confirmation on the actual board. OpenWrt 25.12 has a v2 profile only, using an 8 MiB layout. Reusing it on v3 would be unsafe. There is a historical community report of OpenWrt 19.07 used as an access point, but this is not current maintained support. A source-port investigation is documented in docs/hardware/tplink-tl-wr850n-v3.md. A modern full-featured build cannot fit the reported 4/32 resources; any legacy port would necessarily be a separate minimal experiment.

## Design goals

- Preserve LuCI, UCI, procd, ubus, netifd, firewall4/nftables, dnsmasq, odhcpd, Dropbear and standard package management when selected by the device configuration.
- Keep Wi-Fi, VLAN, QoS/SQM, IPv6, VPN, routing and monitoring packages available through the upstream feeds.
- Reduce image and runtime overhead through configuration-level optimization, not by removing drivers or core services blindly.
- Support low-resource devices through device-specific configurations and optional package sets.
- Track the OpenWrt **25.12** stable branch by default; update deliberately after reviewing upstream changes.

## Repository layout

- `profiles/full-lite.config`: conservative size/debug optimization fragment.
- `configs/`: device-specific candidate OpenWrt `.config` files; see [device status](configs/README.md).
- `scripts/build.sh`: clones upstream OpenWrt, applies a device config plus the Full Lite fragment, resolves dependencies and builds. It chooses a RAM-aware default job count and can reuse compiler outputs with ccache.
- `scripts/test-qemu.sh`: boots the x86-64 combined-ext4 image in QEMU and checks for completed OpenWrt init.
- `.github/workflows/build.yml`: builds every committed device configuration, runs the QEMU virtual-router smoke test, and publishes a GitHub Release when a `v*` tag is pushed.
- `configs/x86_64_generic.config`: generic x86-64 PC/server/VM target; not a universal router image.

## Build locally

On a supported Linux build host, install the dependencies listed in the [OpenWrt build system guide](https://openwrt.org/docs/guide-developer/toolchain/install-buildsystem).

Then:

```sh
git clone https://github.com/vjnzbcsbgf-maker/OpenWrt-Lite.git
cd OpenWrt-Lite
# Put a known-good OpenWrt device .config in configs/<device>.config
DEVICE_CONFIG=configs/<device>.config bash ./scripts/build.sh
```

The build output is placed in `openwrt/bin/`. GitHub Actions discovers every `configs/*.config` file and builds each separately. Push a version tag such as `v0.1.0` to build all configured targets and publish the artifacts and SHA-256 checksums as a GitHub Release. Manual runs build and retain artifacts but do not publish a release.

For a reproducible build, record the exact upstream commit used. The x86-64 generic image is for generic PCs, servers and virtual machines only. It is not compatible with all routers. Every router needs its own validated configuration: target, subtarget, device profile, flash layout and radio drivers must match the hardware exactly.

## Optimization policy

Full Lite does not disable IPv6, Wi-Fi, LuCI, firewalling, DHCP/DNS, VLAN, QoS, VPN support or package management globally. These features can have device-specific package dependencies and remain available in feeds. The device config decides what is built into the image; additional packages can be installed later if flash and RAM permit.

The optimization approach preserves selected packages and device functionality. It reduces build-host pressure with RAM-aware parallelism and accelerates repeat builds with optional ccache. The fragment disables optional kernel debug information (not runtime features). OpenWrt's target-specific compiler defaults, hardening, architecture tuning and linker settings are retained; we do not force unsafe global flags or strip drivers/services to chase a smaller image. Any runtime or image-size tuning must be measured per target against boot, RAM, throughput, latency and feature regression tests. CI boots the generic x86-64 image in QEMU as a smoke test; this does not emulate router-specific SoCs, flash chips, switch silicon, radio calibration or Wi-Fi RF behavior, which still require hardware testing.

`ccache` is enabled automatically when installed; set `USE_CCACHE=0` to disable it or `USE_CCACHE=1` to require it. Set `JOBS=N` to override the RAM-aware parallelism calculation. CI caches compiler outputs between runs and records the exact upstream source commit in build metadata.

## Safety

Never flash an image unless its board name, target, subtarget and image type exactly match the router. Keep a recovery path (failsafe, TFTP, serial or vendor recovery) and a backup of the original firmware. A smaller image is not automatically compatible.

## Upstream and licensing

OpenWrt source: https://github.com/openwrt/openwrt

OpenWrt is distributed under the licenses stated by its individual components. This repository's scripts and configuration fragments are provided under GPL-2.0-or-later. The build script downloads upstream source at build time; this repository is a downstream build/overlay project, not a GitHub fork containing the complete OpenWrt source tree.
