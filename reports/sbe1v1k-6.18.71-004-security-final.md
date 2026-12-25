# SBE1V1K Linux 6.18.71 — 004 closure, security backports, final RAM-boot FIT

Date: 2026-12-25. Only `xiayuya12/OpenWRT-CI` isolated branch
`probe/sbe1v1k-6.18.71` changed. Production main/Releases/6.18.70,
`immortalwrt:owrt` f2cd67e, archive `sbe1v1k-openwrt-73`, partition/eMMC,
U-Boot and Chainloader were untouched. No large-partition or 7.3.10
700-765 content was used.

## Final successful RAM-boot run

- Run: **51771194809**, conclusion **success**
  https://github.com/xiayuya12/OpenWRT-CI/actions/runs/51771194809
- Workflow revision/head: **f07ead90c765c0cdd115f6aa3fd4bfb4f23d678d**
- Artifact: `sbe1v1k-6.18.71-ramboot-fit-51771194809-1`, id **17845305370**,
  GitHub-reported zip size 76,362,277 bytes.
- ZIP CRC test passed and it contains exactly two files:
  - `immortalwrt-qualcommbe-ipq95xx-askey_sbe1v1k-initramfs-uImage.itb`
    size **76,534,716** bytes, SHA256
    **0717c8645f76550127affd50861796486c5a872e555a79e58cbe98cfc41b4197**
  - `sha256sums.txt` size 3,255 bytes, SHA256
    **2616b2a8a3ed808bef7cee54033982aef010fff31b94ab5ac0d6a6724223683a**,
    copied unchanged from the official build manifest.
- The manifest's SBE1V1K initramfs line is
  `0717c864...4197 *immortalwrt-qualcommbe-ipq95xx-askey_sbe1v1k-initramfs-uImage.itb`;
  independently computed FIT SHA256 matches it.
- Downloaded complete artifact SHA256:
  `1789db804c8a862179a5613ef01a7734d5497de7d2426526613548fbed037e03`.

### FIT validation

- FDT magic `0xd00dfeed`; totalsize equals file size 76,534,716.
- Images `/images/kernel-1` and `/images/fdt-1`; one configuration
  `/configurations/config@rtq7300t-rev0`; default resolves to
  `config@rtq7300t-rev0`.
- Kernel description `ARM64 OpenWrt Linux-6.18.71`, arch arm64, gzip;
  configured load and entry both `0x0000000042200000`.
- Decompressed kernel 208,676,872 bytes, SHA256
  `0f7afa075c4c5d8f2d043ee6a60a4f39e579873de768b3a65470bdeaee46718e`;
  decoded banner begins `Linux version 6.18.71 ... aarch64-openwrt-linux-musl-gcc`.
- FDT description `ARM64 OpenWrt askey_sbe1v1k device tree blob`; embedded
  strings include Askey SBE1V1K / `askey,sbe1v1k`.

## 004-* closure

Original failed patch SHA256
`12a81b6f0d7cf3bfb1fd7995be6dff1c4c3ba6904d24297faa3be3b4e869de33`.
Refreshed patch SHA256
**9c37c4c5103925303448cc7d9a3f0a18c4e6c53d2c8a035870c1b522f1b476ca**.

- Audited actual `immortalwrt/luci` commit remains
  d350e7c51abb1a82488bc9c90ba65e4c5604e8b9.
- Current `modules/luci-mod-network/htdocs/luci-static/resources/view/network/wireless.js`
  SHA256 `4ec85d463debf87db75949808d4f3461bf332be110e26cbed614373ce76056ca`.
- Only Hunk #4 was regenerated against that actual current file after all
  adjacent original hunks were applied to a disposable copy. The other ten
  hunks are unchanged.
- Old hunk header `@@ -131,42 +126,33 @@` became
  `@@ -126,42 +126,33 @@`; line count/payload structure retained.
- Current upstream uses `ui.itemlist` and conditional radio status; the
  refreshed old side matches it. The new side retains the original 004
  business intent: use the `up` variable and `ui.itemlist` for radio status,
  append `routertool.renderWirelessState(running, radioDev, wifiNets)`, and
  use `routertool.wirelessNetworkInfo` / `renderWirelessDetails` for network
  status. No router-tool JS or package was removed or reconfigured.
- `git apply --check` of the full refreshed patch on the actual current
  wireless.js passed. Applying it to the disposable current source produced
  normalized content identical (SHA256 d5583193...) to the expected
  current-upstream-adapted output.
- The refreshed patch was committed only as the isolated CI overlay; frozen
  immortalwrt was not edited.

## Four confirmed missing security sets — applied in isolated overlay

- **dropbear**: source stays **2026.94**, Makefile release r3 -> r4, tarball
  SHA e098034a...ae81 unchanged. Overlay replaces `100-pubkey_path.patch`
  (SHA **1a67bb67b09d7a7ddb782bccd4e2ac59ba02d71158797c9f938785d9cd1f134c**)
  merging upstream 6bd8452 authorized_keys-file permission checks with the
  existing OpenWrt custom directory logic. Adds
  `910-CVE-2026-146431-libtomcrypt-timing.patch` (upstream 851c0bd..., SHA
  **5517210fbf3d6a72592ce74dda7632165c958efc9c1d7a7708c81fbd79bc2d52**)
  and `911-CVE-2026-146431-ecdsa-signing-randomisation.patch`
  (upstream 0a33465..., SHA
  **f80568232f7d539219117f1d79732a078d96879a92ec600a59fce2d91cb0fd29**).
  No 2026.95 source upgrade and no plugin/non-security behavior upgrade.
- **dnsmasq-full**: package release r12 -> r13. Added only the 27 official
  v25.12.7 patches missing from f2cd: official 001-004 installed as
  `0001-`...`0004-` so they sort before existing f2cd `001-` (official
  005-013 mapping); official 014 installed under its original name after
  existing `009-`; official 015-036 retain original names/order. Existing
  f2cd patches, including extra 210/220, remain. No source-repo edits.
- **libopenssl3**: isolated Makefile only changes PKG_VERSION 3.5.9 -> 3.5.10,
  PKG_RELEASE 2 -> 1, PKG_HASH ->
  `809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03`.
  Makefile SHA256
  `5565078e30a5b356509c553c6aa35393497a147c0ac007e4d18e6e01bf59f948`.
- **procd**: added four official v25.12.7 2026-12-13 security hotplug
  patches unchanged: 0001 env-array strings (SHA `6e6b7b9583d02710509eb85668fb9ed0cf7e8ae0600d844b4620e0c315e2bf2c`),
  0002 whitelist variables (`39b7c539e61dcf5592ab11b199a3f4cdc7f0c6eb8407cca1007f1d51ba88c026`),
  0004 kernel-only uevents (`b3311b2601c1dd6916f77a7d99c3c87be06653cfb2939015b689e6d81b8d5a22`),
  0005 DEVNAME escape (`7e4476cbb876257667c18532a78849d53800978d340510073944672241578441`).
- uhttpd/uhttpd-mod-ubus, hostapd-common/wpad-openssl, ubus/ubusd/rpcd,
  firewall4 and odhcpd were not changed (already covered or no direct
  missing patch). busybox was not changed; master-only delta stays noted
  pending.

## Build evidence and only tooling adjustments

- First complete overlay compile run **51766851174**, revision
  e3c437a9134a529981cb74706e481835227b6bf5, compiled successfully with all
  overlays. Staging found 0 FIT because formal Config/GENERAL.txt sets
  `CONFIG_TARGET_ROOTFS_INITRAMFS=n`; no binary existed to attach.
- For final run f07ead90, only the ephemeral isolated `.config` overrides
  `CONFIG_TARGET_ROOTFS_INITRAMFS=n` to `y` before defconfig, so this is the
  Boot-from-RAM validation variant of the same kernel/package build. The
  production Config/GENERAL file, main, packages and userland config are not
  changed. This is not a package deletion or userland configuration switch.
- Earlier API tree omitted base_tree after a transient API failure; repaired
  from complete parent 544 tree before final build. Successful final run's
  checkout contains Scripts/Config and all overlaid files; those incidental
  failed harness runs produced no release/FIT and changed no frozen object.
- Final run all steps, including overlay SHA verification, Settings SHA
  lock, prepare exit0, download, compile, staging, upload all succeeded.
- Prepare kernel reject count remains 0. No package `.rej` in final run.
- `438-foresee-adapted.patch` is absent from the frozen GitHub f2cd tree and
  was neither created nor modified. No 438-named file was touched.

## Frozen refs after success

- main: 3e3de6a4e25ee4ad3cb43212864a7db3e55a0520
- source owrt: f2cd67e8f189f612a1f1de7c23035e2c5e786da8
- archive main: e4e3e780a7b7c94d3dc46b2fc47fa04900c51cc7
- Release 490530814 remains the production 6.18.70 release, updated_at
  2026-12-21T00:09:50Z. No 6.18.71 Release created.
- Only deliverable outputs: the single SBE1V1K initramfs `.itb` and official
  `sha256sums.txt`.
