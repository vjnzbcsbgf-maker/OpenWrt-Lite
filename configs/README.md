# Device configurations

Place one validated OpenWrt `.config` per supported router in this directory, for example `configs/vendor_model.config`.

A valid configuration must come from the matching OpenWrt target/subtarget and select the exact device profile. Preserve the hardware's required NAND/NOR/eMMC layout, image type, Ethernet switch, wireless chipset and calibration data handling.

Recommended starting point:

1. Check the exact model and hardware revision on the OpenWrt Table of Hardware.
2. Use the matching device profile from the selected upstream stable branch.
3. Build the unmodified upstream configuration first.
4. Apply the Full Lite fragment and compare image size, boot, RAM use, Wi-Fi, Ethernet, VLAN, IPv6, firewall, QoS and recovery behavior.
5. Commit the resulting known-good `.config` here only after successful validation on that exact device.

Do not submit a generic configuration or assume that two routers with similar names share a flash layout. No device is officially supported until its image has been built and tested.
