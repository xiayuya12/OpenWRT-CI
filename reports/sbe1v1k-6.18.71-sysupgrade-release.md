# SBE1V1K 6.18.71 formal sysupgrade build and isolated prerelease

Date: 2026-12-25. This record exists only on isolated branch
`xiayuya12/OpenWRT-CI:probe/sbe1v1k-6.18.71`. No main, production
6.18.70 release, archived repository, partition layout, eMMC layout, U-Boot
or Chainloader change was made. No large-partition or probe-7.3.10 content
was introduced.

## Final build and publication receipt

- Successful run: **51784423255**
  https://github.com/xiayuya12/OpenWRT-CI/actions/runs/51784423255
- Tested workflow revision: **07d070be26585c4becef4f9cea2f0ca4ca7746df**
- Run conclusion: **success**; prepare exit **0**, kernel rej_count **0**.
- Artifact: `sbe1v1k-6.18.71-sysupgrade-51784423255-1`,
  id **17850040165**, GitHub-reported archive bytes 64,222,599,
  API digest sha256 `8f3c437a4f43822729cc9c2519a49563f3dd547319308474baa5d0829148e2ad`.
- Downloaded full ZIP independently matched that digest, passed CRC test,
  and contained exactly two files.
- Published Release id **497477337**, URL
  https://github.com/xiayuya12/OpenWRT-CI/releases/tag/IPQ95XX-xiayuya12-sbe1v1k-6.18.71-sysupgrade-prerelease-20261225
  - tag `IPQ95XX-xiayuya12-sbe1v1k-6.18.71-sysupgrade-prerelease-20261225`
  - draft=false, prerelease=true, published 2026-12-25T15:56:09Z
  - tag target: 07d070be26585c4becef4f9cea2f0ca4ca7746df (tested revision)
  - asset id 941436267: `immortalwrt-qualcommbe-ipq95xx-askey_sbe1v1k-squashfs-sysupgrade.bin`,
    **64,286,986 bytes**, remote digest and local SHA256 both
    **8e4c3027fb60c2ed4071e179e6c510a3529675877800e509a2d31474336611b7**
  - asset id 941436270: `sha256sums.txt`, 2,322 bytes, remote digest and
    local SHA256 both
    `ab5910a38b960fe054abb9cca991e132c77fa7e8c1174f22fa5678504ddde1a7`
  - API reports exactly two assets.
- Workflow permissions remain contents:read/actions:read and the workflow
  does not create Releases. Publication was an explicit separate operation
  using the authenticated repo-scoped gh CLI against a new tag; it did not
  alter main or production Release.

## Reused verified baseline and output-only switch

The isolated overlay still hashes and applies:

- 003 patch `3be8a40657615b4f973408b7fcc0180632a58e97d6df95d375c740d55a71740d`
- 004 patch `9c37c4c5103925303448cc7d9a3f0a18c4e6c53d2c8a035870c1b522f1b476ca`
- dropbear Makefile r4, fused 100 `1a67bb67b09d7a7ddb782bccd4e2ac59ba02d71158797c9f938785d9cd1f134c`,
  timing `5517210f...bc2d52`, ECDSA randomisation `f8056823...fd29`
- dnsmasq 27 missing official patches and Makefile r13
- OpenSSL Makefile version 3.5.10-r1 official hash `809c7302...6ca03`
- procd four 2026-12-13 hotplug backports.

Only workflow output handling was switched from the prior optional
initramfs probe artifact to the formal mainline EmmcImage squashfs
sysupgrade:

- The prior ephemeral `CONFIG_TARGET_ROOTFS_INITRAMFS=y` override was
  removed. The original formal Config/GENERAL selection is copied unchanged.
- Pre-defconfig check requires `CONFIG_TARGET_ROOTFS_INITRAMFS=n`. After
  defconfig, where kconfig omits unset boolean=n symbols, workflow requires
  `CONFIG_TARGET_ROOTFS_SQUASHFS=y` and asserts no
  `CONFIG_TARGET_ROOTFS_INITRAMFS=y`.
- No package selection, business code or production configuration changed.
- Stage/upload accepts only exact
  `immortalwrt-qualcommbe-ipq95xx-askey_sbe1v1k-squashfs-sysupgrade.bin`
  from `bin/targets/qualcommbe/ipq95xx`, verifies it with the official build
  `sha256sums`, and stages only that binary plus manifest as
  `sha256sums.txt`.
- A transient first sysupgrade run 51783625822 failed only the added log
  assertion because kconfig omits boolean=n. Fix 07d070be asserts the
  resolved SQUASHFS=y/!INITRAMFS=y state; no build/config change.

## Independent final binary validation

- Filename:
  `immortalwrt-qualcommbe-ipq95xx-askey_sbe1v1k-squashfs-sysupgrade.bin`
  (exact formal sysupgrade suffix, not `.itb`/initramfs).
- bytes **64,286,986**, SHA256
  **8e4c3027fb60c2ed4071e179e6c510a3529675877800e509a2d31474336611b7**.
- Official build manifest line:
  `8e4c3027fb60c2ed4071e179e6c510a3529675877800e509a2d31474336611b7 *immortalwrt-qualcommbe-ipq95xx-askey_sbe1v1k-squashfs-sysupgrade.bin`.
  Independent Python SHA256 calculation matched; workflow staging
  `sha256sum -c` succeeded; GitHub asset digest matches.
- Container is OpenWrt mainline `EmmcImage`:
  `append-rootfs | pad-to 64k | sysupgrade-tar | append-metadata`.
  Tar members are `sysupgrade-askey_sbe1v1k/`, CONTROL (20 bytes),
  kernel (6,146,100 bytes), root (58,130,432 bytes).
- CONTROL is exactly `BOARD=askey_sbe1v1k\n`.
- Kernel member SHA256 `73285a004771e769e9ea511e4bc873f04741cd4fce638dfc4c391306a4170920`,
  FDT magic d00dfeed, images `/images/kernel-1` and `/images/fdt-1`,
  configuration `config@rtq7300t-rev0`; description
  `ARM64 OpenWrt Linux-6.18.71`, arch arm64, gzip, load and entry both
  `0x0000000042200000`.
- Root member SHA256 `da5bab78076245cdbfed6be51852f4d431f32c8eeca70276d1834ad2a03cda3b`,
  first four bytes `hsqs`, SquashFS confirmed (compressed size from root
  58,130,432).
- Appended fwtool metadata marker `FWx0` at offset 64,286,970 parses to:
  metadata_version 1.1, compat_version 1.0, supported_devices
  `["askey,sbe1v1k"]`, version dist `ImmortalWRT`, version `SNAPSHOT`,
  revision `r0-f2cd67e`, target `qualcommbe/ipq95xx`, board
  `askey_sbe1v1k`. All target/board/compat checks passed.

## Installed rootfs evidence

The final squashfs was extracted read-only to inspect its apk installed DB
(427 entries). Relevant actual installed versions:

- dropbear **2026.94-r4**
- dnsmasq-full **2.93-r13**
- libopenssl3 **3.5.10-r1**
- procd/procd-ujail/procd-seccomp **2026.11.05~3ab8f5cc-r1** (same version
  with the four backports compiled)
- uhttpd/uhttpd-mod-ubus 2026.11.05~93b05e0b-r2
- hostapd-common/wpad-openssl 2026.11.06~6d3d7784-r16
- ubus/ubusd 2026.10.28~db20eff5-r1; rpcd 2026.10.28~469d7852-r1
- firewall4 2026.11.08~3722eadc-r6
- odhcpd-ipv6only 2026.12.06~2ff11d6b-r1
- busybox 1.38.0-r5 (not expanded)
- luci-app-router-tool 20261127-r6; luci-base 26.358.33286~d350e7c.

This confirms actual installed artifact content, not just source assumptions.

## Freeze checks

- main 3e3de6a4e25ee4ad3cb43212864a7db3e55a0520 unchanged.
- immortalwrt owrt f2cd67e8f189f612a1f1de7c23035e2c5e786da8 unchanged.
- archive main e4e3e780a7b7c94d3dc46b2fc47fa04900c51cc7 unchanged.
- Production Release 490530814 before/after REST response snapshots have
  identical SHA256
  `468ce2064173bcfbc7654931f2d1c2ef0177fc8c7ff8e76f32816f258c8ce502`;
  still non-draft/non-prerelease with the same 16 original assets and
  updated_at 2026-12-21T00:09:50Z. It was neither overwritten nor deleted.
- New prerelease is the only 6.18.71/sbe1v1k release added; tag points to
  tested isolated revision.
- `438-foresee-adapted.patch` remains absent from frozen tree and untouched.
- Only release assets are the final squashfs sysupgrade and its official
  sha256sums.txt.
