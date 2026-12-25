# SBE1V1K 6.18.71 build-blocker closure and OpenWrt 25.12.7 security audit

Date: 2026-12-25. Scope is only isolated branch
`xiayuya12/OpenWRT-CI:probe/sbe1v1k-6.18.71`. Main, Releases, production
6.18.70, `immortalwrt:owrt` f2cd67e, the archived 7.3 repo, partition/eMMC,
U-Boot and Chainloader were not edited.

## Frozen kernel baseline

- Official `linux-6.18.71.tar.xz` SHA256:
  `d11c81147c62c5e79497a5b21c53e157cc76ffca768b677f52d8433664896536`.
- Source commit remains f2cd67e8f189f612a1f1de7c23035e2c5e786da8.
- 438-foresee-adapted.patch was not present in the frozen GitHub tree
  (tree search finds only unrelated MTK/Uboot FORESEE patches) nor was it
  created/modified here; no anchor under that name was changed.
- The 6.18.71 tarball/checksum handling in Settings was not changed.
- No large-partition or probe-7.3.10 700-765 exclusion/audit content entered
  this branch.

## Mandatory build blocker: 003 patch closed

Prior failed run 51738178915 stopped in
`package/emortal/luci-app-router-tool/patches/003-align-overview-port-traffic-counters.patch`
at its overview template hunk. The actual LuCI feed was pinned for the probe:

- feed repository: `immortalwrt/luci`, commit
  `d350e7c51abb1a82488bc9c90ba65e4c5604e8b9`;
- template `modules/luci-mod-status/ucode/template/admin_status/index.ut`
  SHA256 `9d189a0f3d670690ec62e3ee1156a901e3152305b99777fcc464fe3c2d6aa`.

At this revision the overview function moved from old hunk line 62 to line 64
and now contains `statusUI = ui;` before `ui.instantiateView('status/index')`.
Only the third hunk was refreshed:

- hunk header `@@ -62,7 +62,7 @@` became `@@ -64,8 +64,8 @@`;
- the real upstream `statusUI = ui;` line was added as context;
- payload remains exactly
  `-\t\tui.instantiateView('status/index');`
  `+\t\tui.instantiateView('status/index-router-tool');`.
- old patch SHA256 `aa6a503e96ae14d475360d7d5e560c2cf14f77573e4b3b379444b87bb030b062`;
  refreshed SHA256
  **`3be8a40657615b4f973408b7fcc0180632a58e97d6df95d375c740d55a71740d`**.
- patch delta: one line removed (old hunk header), two added (new header and
  context line); no code payload changes, package deletion or config switch.
- validated with `git apply --check` on the actual d350e7c template; original
  patch fails there with "patch does not apply".
- integrated only as an ephemeral overlay in the isolated CI branch commit
  `6d56f3dd39e6add138b1d2c50596959729a4bc23`. The audited luci commit and
  template hash are rechecked in the workflow.

## Run after 003 fix

- Run **51759745963**:
  https://github.com/xiayuya12/OpenWRT-CI/actions/runs/51759745963
- Workflow revision **6d56f3dd39e6add138b1d2c50596959729a4bc23**.
- 003 **passed**: package no longer stopped at overview-router-tool.ut.
- The build then reached `004-integrate-wireless-settings.patch` and failed
  at its hunk #4 (1 of 11 hunks), target
  `htdocs/luci-static/resources/view/network/wireless-router-tool.js`.
  004 was not authorized/changed here.
- Build failure diagnostics artifact:
  `sbe1v1k-6.18.71-build-failure-51759745963-1`, id **17838923232**.
- Package reject: one
  `build_dir/target-aarch64_cortex-a53_musl/luci-app-router-tool/htdocs/luci-static/resources/view/network/wireless-router-tool.js.rej`,
  size 2807, SHA256
  **`d9850f84f74e0541aa3df10b4959c9487cba7c2fa5f5a37a143beee365f49ea3`**.
  This is a package reject after prepare, not a kernel prepare reject.
- No FIT and no FIT sha256sums were produced. Therefore no binary is offered
  for hardware testing from this run. Release list unchanged.

## 25.12.7 security audit

Primary references:

- official OpenWrt v25.12.7 release notes obtained from GitHub release body
  (`openwrt/openwrt`, tag v25.12.7), saved locally for analysis;
- official `v25.12.7` package Makefiles/patches and
  `v25.12.6...v25.12.7` commit list;
- GitHub advisories for `openwrt/uhttpd`, `openwrt/odhcpd`;
- upstream Dropbear `DROPBEAR_2026.94...DROPBEAR_2026.95` commits and CHANGES;
- actual f2cd package Makefiles/patch trees and the pinned hostap source.

No 25.12.7 security overlay was committed because the mandatory 003 path
still encounters the unmodified 004 build blocker. The table distinguishes
already-present fixes from confirmed missing fixes; "missing/pending" means
not newly merged into the tested build, not that it was silently patched.

| component / frozen value | 25.12.7 security evidence | conclusion |
|---|---|---|
| dropbear **2026.94-r3**, tarball SHA e098034a...ae81 | 2026.95 CHANGES: CVE-2026-146431 signing timing; commit 851c0bd libtomcrypt timing, 0a33465 ecdsa randomisation; authorized_keys permission commit 6bd8452. f2cd has old 100 patch and no timing fixes. | **Confirmed missing, not merged.** Both timing commits and an upstream6bd-derived refreshed 100 patch were dry-run clean on actual 2026.94 source; proposed release r4 only locally, not in tested run. |
| uhttpd / uhttpd-mod-ubus **2026.11.05~93b05e0b-r2** | GHSA-788h... critical heap corruption fixed >=2026.11.05~93b05e0b; GHSA-p2hf... High script-slot DoS fixed same version. GHSA-8m22... over-read fixed >=2026.10.19~ca796d7d; older smuggling/type-confusion ranges below this snapshot. | **Already present.** Actual source pin 93b05e0b65d91... equals GHSA fixed version; no duplicate patch. |
| hostapd-common / wpad **2026.11.06~6d3d7784784-r16** | Official stable patches 040-043 correspond advisory 2026-2 PMKSA network_ctx/AKMP, 2026-3 SAE H2E NULL, 2026-4 mesh AMPE MIC length, 2026-5 RADIUS Message-Authenticator. | **Already present in pinned upstream source.** Direct inspection of f2cd commit 6d3d778 source found the added checks in wpa.c/sae.c/mesh_rsn.c/radius.c; no duplicate patch. |
| ubus / ubusd **2026-10-28**, rpcd **2026-10-28** | Official v25.12.7 stable pins are older (ubus 2026-06-28, rpcd 2026-10-04); v25.12.7 commit list has no direct ubus/rpcd replacement. rpcd exposure to iwinfo scan OOB is fixed in iwinfo data parser. | **Already newer / no direct new patch identified.** Not changed. |
| dnsmasq-full **2.93-r12** | Official v25.12.7 supplies 38 dnsmasq patch files. f2cd 001-009 map to official 005-013; f2cd extra 210/220 exist. Official missing families are 001-004 (double-free/information disclosure/hotplug chars) and 014-036 (TFTP path, UAF, DNS/UDP, DNSSEC, OOB, DHCPv6 relay etc). | **Confirmed missing security set, not merged.** 27 missing official patches (4+23) were staged only locally; no build verification. Repackaging would bump r12->r13. |
| firewall4 **2026-11-08 (3722eadc088c...), r6** | No dedicated 25.12.7 security update for firewall4 in release notes/commit list; official stable v25.12.7 still uses 2025-03-17 base. | **Already newer snapshot / no requested 25.12.7 patch.** Not changed. |
| libopenssl3 **3.5.9-r2**, tarball SHA603f...859a | Official v25.12.7 updates OpenSSL 3.5.9->**3.5.10**, SHA256 `809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03`, for multiple security fixes. | **Confirmed missing, not merged.** A minimal Makefile version/hash bump was staged only locally; no claimed compile. |
| procd **2026-11-05 (3ab8f5cc...)**, r1, no in-tree patches | Official v25.12.7 adds four hotplug security patches authored 2026-12-13: 0001 env-array string validation, 0002 whitelist variables, 0004 kernel-only uevents, 0005 DEVNAME escape. f2cd pin predates them. | **Confirmed missing, not merged.** Four official patches were staged only locally. |
| busybox **1.38.0-r5** | Official v25.12.7 stable baseline1.37.0-r8 backports fixes from busybox1.38.0 and master (udhcpc, tar, awk, nslookup etc). f2cd already uses newer1.38.0. | **Partly already present; master-only delta not confirmed here.** Mark missing/pending for exact patch-by-patch master delta; no blind duplicate patch. |
| odhcpd **2026-12-06 (2ff11d6b...)**, r1 | Advisory DNR uninitialized read/crash fixed main d9dd1aa package2026.12.05; IA_PD underread fixed main682804 previous version2026.10.28. f2cd snapshot2026-12-06 is after both fixed main versions. | **Already present by newer snapshot; no duplicate patch.** |

### Audit source evidence

- Official uhttpd advisory API:
  GHSA-788h-w5m4-j5xv patched `2026.11.05~93b05e0b`;
  GHSA-p2hf-3hpj-hfpc same; GHSA-8m22-f4hp-hpp4 fixed
  `2026.10.19~ca796d7d`; GHSA-3xm4-mpqv-q3wr older fixed range below.
- Official odhcpd GHSA-qpq7-cgh5-85q3 and GHSA-87q4-p8hw-cwp8 descriptions.
- hostap source pin verified by partial fetch at commit
  `6d3d778451a9329085eab5777386db0b78d56987` from upstream hostap.
- Dropbear security patch source commits and local SHA256:
  851c0bd... patch `5517210f...bc2d52`; 0a33465... patch
  `f8056823...fd29`; refreshed 100 patch `1a67bb67...134c`.
- procd official patch source SHAs:
  6e6b7b...bf3f2c, 39b7c5...c026, b3311b...5a22, 7e4476...78441.

## Final state

- Isolated branch tested revision:
  `6d56f3dd39e6add138b1d2c50596959729a4bc23`.
- Mandatory 003 blocker: fixed and exercised; next unmodified 004 blocker
  prevented FIT, so per request receipt supplies only failure logs/reject
  SHA256 and this security table, not a bootable ITB.
