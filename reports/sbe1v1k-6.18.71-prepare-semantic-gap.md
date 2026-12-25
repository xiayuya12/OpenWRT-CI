# SBE1V1K Linux 6.18.71 prepare probe — semantic-gap record

This record exists only on `xiayuya12/OpenWRT-CI` branch
`probe/sbe1v1k-6.18.71`. It does not modify `main`, the production
6.18.70 settings/releases, `xiayuya12/immortalwrt` `owrt`, or the archived
`sbe1v1k-openwrt-73` repository.

## Provenance

- Successful prepare-only probe run: **51732221398**
  https://github.com/xiayuya12/OpenWRT-CI/actions/runs/51732221398
- Probe workflow revision: **b321b1372ba249e6ee239728eaef0105d362103b**
- Frozen source: `xiayuya12/immortalwrt` commit
  `f2cd67e8f189f612a1f1de7c23035e2c5e786da8` (same source as production
  6.18.70). Branch remained `owrt` at this commit during the probe.
- Baseline: 6.18.70. Target: 6.18.71.
- Official signed checksum list `cdn.kernel.org/.../v6.x/sha256sums.asc`
  resolved `linux-6.18.71.tar.xz` to
  `d11c81147c62c5e79497a5b21c53e157cc76ffca768b677f52d8433664896536`.
  CI Settings and kernel download both used that value.
- Probe evidence artifact id `17827377212`, name
  `sbe1v1k-6.18.71-prepare-51732221398-1`, 2,485,131 bytes.
- Target symbols recorded: `CONFIG_TARGET_qualcommbe=y`,
  `CONFIG_TARGET_qualcommbe_ipq95xx=y`,
  `CONFIG_TARGET_qualcommbe_ipq95xx_DEVICE_askey_sbe1v1k=y`.

## Prepare result

- `make -j$(nproc) V=s target/linux/prepare`: **exit 0**, status success.
- Applied patch operations in log: **745** (all `plaintext`; queue counts:
  generic backport 230, generic pending 272, generic hack 92,
  qualcommbe platform 151).
- Hard rejects: **rej_count = 0**. No conflict path and no `.rej` SHA256
  exists because no `.rej` was produced. No reversed/already-applied,
  malformed or "does not apply" hard failure was logged.
- `.orig` backups: **107**, created by patch command while applying/modifying
  existing files. Their complete inventory with each SHA256 is in the probe
  artifact `source-audit.md` / `source-audit.json` and raw copies under
  `originals/`. These 107 are patch backups, **not** rejected files.
- One filename present in GitHub contents of frozen `pending-6.18`,
  `791-tg3-Fix-DMA-allocations-on-57766-devices.patch`, is not seen among
  the 745 logged applications. It produced no reject and is outside SBE1V1K;
  this is pre-existing queue selection and no change was made for it.

## Duplicate/hard-conflict conclusion

No duplicate or hard-conflict patch was detected at the per-file apply level:
all applied operations completed and `rej_count=0`. No patch payload was
rebased, no source was modified, and no archive branch was edited.

## Soft semantic gap (must be considered before declaring build/runtime clean)

GNU `patch -f` accepted context drift by shifting text and/or ignoring fuzzy
context. That is weaker than a bit-for-bit clean application and is recorded
here as the semantic gap:

- **161 unique patches / 530 hunks** applied with line offsets.
- **13 patches / 16 hunks** were applied with fuzz (all 13 also had offsets).
- Absolute hunk offset maximum: **325 lines**.
- Queue breakdown:

| queue | applied | offset patches | fuzz patches | offset hunks | fuzz hunks |
|---|---:|---:|---:|---:|---:|
| generic/backport-6.18 | 230 | 55 | 1 | 184 | 1 |
| generic/pending-6.18 | 272 | 63 | 8 | 205 | 10 |
| generic/hack-6.18 | 92 | 29 | 3 | 93 | 3 |
| qualcommbe/patches-6.18 (SBE target) | 151 | 14 | 1 | 63 | 2 |

SBE target-specific soft gaps (14 offset patches, one also fuzz):

| patch | offset hunks | offset range | fuzz |
|---|---:|---:|---|
| `0313-net-pcs-ipq9574-modes-and-bringup.patch` | 2 | -13..-1 | 2 hunks, fuzz 2 |
| `0325-MAINTAINERS-Add-maintainer-for-Qualcomm-PPE-driver.patch` | 1 | -2 | none |
| `0358-clk-ipq5332-gpll0-aux-output.patch` | 1 | +1 | none |
| `0360-clk-ipq5332-nsscc-contracts.patch` | 1 | +1 | none |
| `0362-net-ethernet-qualcomm-ppe-fix-rx-dma-mapping-direction.patch` | 7 | -2..+1 | none |
| `0500-02-net-ppe-bridge-membership.patch` | 2 | +2 | none |
| `0520-net-ppe-virtual-port-redirect-ownership.patch` | 5 | +1..+2 | none |
| `0608-net-ethernet-qualcomm-ppe-bound-edma-napi-budgets.patch` | 1 | +1 | none |
| `0609-net-clear-routed-dsa-offload-mark.patch` | 2 | -2..-1 | none |
| `0642-02-net-ppe-edma-rx-buffer-and-napi-lifetime.patch` | 18 | -2..+2 | none |
| `0657-net-ppe-vp-uplink-lifecycle.patch` | 2 | +1 | none |
| `0670-net-ethernet-qualcomm-ppe-honor-RPS-core-bitmap.patch` | 1 | +1 | none |
| `0696-net-ppe-recover-short-EDMA-RX-refills.patch` | 19 | +1..+2 | none |
| `2015-01-clk-ipq5332-common-pll.patch` | 1 | +1 | none |

The SBE trace-only `2980-net-qrtr-add-trace-only-ns-diagnostics.patch` is not
in that warning list: its two files applied without offset/fuzz in the probe
log. The earlier 6.18.69 rcvbuf patch and 2981 uninitialized-filter workaround
are not present in this frozen baseline. `MHI_BUS_PCI_GENERIC` was not added.

## Upstream 6.18.70→6.18.71 delta and minimal-rebase basis

Official incremental `patch-6.18.71.xz` (7,142,116 bytes compressed,
45,815,784 bytes expanded, local SHA256 of expanded text
`3c394e020360417eced9eed4da9d17e6528b819f3814d86464b13af0acc83c28`)
contains 13,597 file sections. It changes, among many others,
`include/linux/filter.h`, `net/core/filter.c`, `net/core/sock.c`,
`net/qrtr/af_qrtr.c`, `net/qrtr/mhi.c`, `net/qrtr/ns.c`,
`drivers/bus/mhi/host/*`, `drivers/pci/controller/dwc/pcie-qcom.c`,
QCOM clocks, SMEM, Realtek PHY and the Qualcomm Ethernet/PPE area.

Static path intersection: **125 of 230 frozen backport-6.18 patches** touch at
least one path also changed by the official incremental patch. This is only a
priority list for semantic review; path intersection alone is not proof of a
duplicate or conflict, and prepare showed no hard rejection.

Minimal-rebase basis (recorded, **not applied**):

1. Keep the frozen production patch payloads and source baseline unchanged.
2. If a later authorized round refreshes text, first review only the SBE
   platform fuzz/offset set above (especially `0313-net-pcs-ipq9574` fuzz2),
   then other offset patches. Refresh hunk context/line offsets only; do not
   change actual code semantics without separate evidence.
3. Prioritize semantic review of upstream QRTR/MHI/PPE/clock changes against
   local `2980` trace and qualcommbe targets; no force-push/rebase was done.
4. Treat prepare exit0 as patch-application success only, not proof that
   fuzzy hunks are semantically correct or that firmware boots. Compile/FIT
   and hardware checks remain separate evidence.

## Optional RAM-boot FIT build attempts (no FIT produced)

These attempts are separate from the successful prepare result above. They
did not modify the patch payloads, kernel version, source base, main branch or
any Release.

- Build-mode run **51733803889**, revision
  `2f81481ad5fabeb92e6bf722d7322c1b94147b0a`: `target/linux/compile`
  completed, then parallel `make world` stopped at
  `package/feeds/packages/libpam failed to build`; no detail was visible
  without the serial fallback.
- Build-mode run **51738178915**, revision
  `1a754192e236a5f844ef419f65b37c4d66c4cb98`: after the same parallel
  libpam stop, the official-style `make -j1 V=s` fallback proceeded.
  `target/linux/compile` was complete/up to date (`time:
  target/linux/compile#0.13#0.28#0.40`). The fallback then stopped in the
  userspace package `package/emortal/luci-app-router-tool`, patch
  `003-align-overview-port-traffic-counters.patch`: its hunk for
  `root/usr/share/ucode/luci/template/admin_status/overview-router-tool.ut`
  failed at line 62 and saved the package's own `.rej`.
  This is not a `target/linux/prepare` reject and not one of this task's
  kernel `.orig` inventory. It is an unpinned external optional LuCI package
  drift relative to the earlier production build; no package/source edit or
  exclusion was made to force a FIT.
- Consequently **no FIT and no FIT sha256sums were produced/uploaded** for
  6.18.71. The only uploaded artifact for run 51738178915 is failure
  diagnostics (`sbe1v1k-6.18.71-build-failure-51738178915-1`, id
  17832480325). No Release was created, and no 6.18.71 image is offered as a
  Boot-from-RAM deliverable.
