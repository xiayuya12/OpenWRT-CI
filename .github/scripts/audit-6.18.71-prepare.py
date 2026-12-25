#!/usr/bin/env python3
"""Inventory a prepare-only probe without changing source or hiding failure."""
import argparse
import hashlib
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wrt", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--source-commit", required=True)
    ap.add_argument("--workflow-revision", required=True)
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()
    wrt, report = Path(args.wrt), Path(args.report)
    report.mkdir(parents=True, exist_ok=True)
    rejdir, origdir = report / "rejects", report / "originals"
    rejdir.mkdir(exist_ok=True)
    origdir.mkdir(exist_ok=True)
    # Only kernel build output and target/linux can contain patch overflow.
    # Never scan the full workspace (feeds and host artifacts are unrelated).
    candidates = []
    for root in (wrt / "build_dir", wrt / "target" / "linux"):
        if root.exists():
            candidates.append(root)
    found = []
    for root in candidates:
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in (".git", ".ccache")]
            for name in files:
                if name.endswith((".rej", ".orig")):
                    p = Path(base) / name
                    found.append(p)
    rejs, origs = [], []
    for i, p in enumerate(sorted(found, key=lambda x: str(x).lower())):
        rel = p.relative_to(wrt).as_posix()
        item = {"path": rel, "size": p.stat().st_size, "sha256": sha256(p)}
        if p.name.endswith(".rej"):
            out = rejdir / f"{len(rejs)+1:03d}-{p.parent.name}-{p.name}"
            shutil.copyfile(p, out)
            item["artifact_copy"] = out.relative_to(report).as_posix()
            item["conflict_log"] = out.relative_to(report).as_posix()
            item["target_rel"] = rel[:-4]
            rejs.append(item)
        else:
            out = origdir / f"{len(origs)+1:03d}-{p.parent.name}-{p.name}"
            shutil.copyfile(p, out)
            item["artifact_copy"] = out.relative_to(report).as_posix()
            origs.append(item)
    # Capture quilt / patch bookkeeping if the failed queue left it behind.
    bookkeeping = []
    for name in (".pc/applied-patches", ".pc/last-patch"):
        for p in (wrt / "build_dir").glob(f"target-*/linux-qualcommbe_ipq95xx/linux-*/.pc/*") if (wrt / "build_dir").exists() else []:
            if p.is_file() and p.name in ("applied-patches", "last-patch"):
                item = {"path": p.relative_to(wrt).as_posix(), "sha256": sha256(p)}
                bookkeeping.append(item)
    try:
        rc = int((report / "prepare-exit-code.txt").read_text().strip())
    except Exception:
        rc = None
    log = report / "prepare.log"
    log_size = log.stat().st_size if log.exists() else 0
    audit = {
        "schema": 1,
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
        "run_id": args.run_id,
        "workflow_revision": args.workflow_revision,
        "source_commit": args.source_commit,
        "baseline_kernel": "6.18.70",
        "target_kernel": "6.18.71",
        "prepare_exit_code": rc,
        "prepare_status": "success" if rc == 0 else "failed",
        "log_bytes": log_size,
        "rej_count": len(rejs),
        "orig_count": len(origs),
        "rejects": rejs,
        "originals": origs,
        "bookkeeping": bookkeeping,
        "note": "Paths are relative to ephemeral cloned source; raw .rej/.orig copies are included.",
    }
    (report / "source-audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# SBE1V1K Linux 6.18.71 prepare source-audit (mechanically collected)",
        "",
        f"- run_id: {args.run_id}",
        f"- workflow_revision: {args.workflow_revision}",
        f"- source_commit: {args.source_commit}",
        "- baseline: 6.18.70; target: 6.18.71",
        f"- prepare_exit_code: {rc}",
        f"- prepare_log_bytes: {log_size}",
        f"- rej_count: {len(rejs)}",
        f"- orig_count: {len(origs)}",
        "",
        "## Reject files (.rej)",
        "",
    ]
    if rejs:
        lines += ["| # | tree-relative .rej path | target path | bytes | sha256 | artifact copy |",
                  "|---:|---|---|---:|---|---|"]
        for i, x in enumerate(rejs, 1):
            lines.append(f"| {i} | `{x['path']}` | `{x['target_rel']}` | {x['size']} | `{x['sha256']}` | `{x['artifact_copy']}` |")
    else:
        lines.append("No .rej files were found under build_dir or target/linux.")
    lines += ["", "## Original backups (.orig)", ""]
    if origs:
        lines += ["| # | tree-relative .orig path | bytes | sha256 | artifact copy |", "|---:|---|---:|---|---|"]
        for i, x in enumerate(origs, 1):
            lines.append(f"| {i} | `{x['path']}` | {x['size']} | `{x['sha256']}` | `{x['artifact_copy']}` |")
    else:
        lines.append("No .orig files were found under build_dir or target/linux.")
    lines += ["", "Full raw logs and machine-readable inventory are in this same artifact.", ""]
    (report / "source-audit.md").write_text("\n".join(lines), encoding="utf-8")
    # Standard checksum list for copied failure artifacts.
    checks = []
    for x in rejs + origs:
        checks.append(f"{x['sha256']}  {x['artifact_copy']}")
    (report / "failure-files.sha256sums.txt").write_text("\n".join(checks) + ("\n" if checks else ""), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
