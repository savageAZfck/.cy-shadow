#!/usr/bin/env python3
"""Offline verification for the 20-repository PROBE sweep.

Re-checks all SHA-256-sealed Arm A/Arm B bundles, frozen T0 manifests, and
locked pint artifacts, then re-runs every standalone reproducer for the 19
newly frozen repositories under sandbox-exec with network denied. Never reads
or unlocks ground_truth/.
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NEW_REPOS = ["networkx", "opshin", "pygments", "jsonschema",
             "remeda", "liquidjs", "jose", "msgpack-javascript", "mathjs",
             "sqlglot", "pypdf", "fonttools", "weasyprint", "prefect",
             "hono", "echarts", "svelte", "pdf.js", "openlayers"]
PINT_ARTIFACTS = [
    "probe_eval/pint_arm_a_baseline.json",
    "probe_eval/pint_arm_b_cy_shadow_v2.json",
    "probe_eval/pint_ablation_scoring_v2.json",
    "probe_eval/pint_reference_fixes.json",
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_tree(root):
    entries = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace("\\", "/")
            if os.path.islink(full):
                entries.append({"path": rel, "type": "symlink", "target": os.readlink(full)})
            else:
                entries.append({"path": rel, "type": "file", "size": os.path.getsize(full),
                                "sha256": sha256_file(full)})
    h = hashlib.sha256()
    for e in entries:
        h.update(json.dumps(e, sort_keys=True).encode() + b"\n")
    return h.hexdigest()


def check_seal(path):
    seal = path + ".sha256"
    if not os.path.isfile(path) or not os.path.isfile(seal):
        raise SystemExit(f"✗ missing seal: {path}")
    want = open(seal).read().split()[0].strip()
    got = sha256_file(path)
    if want != got:
        raise SystemExit(f"✗ seal mismatch: {path}")


def main():
    check_count = 0
    for repo in NEW_REPOS:
        meta = json.load(open(os.path.join(ROOT, "manifests", f"{repo}.meta.json")))
        fdir = os.path.join(ROOT, "frozen", repo)
        if os.path.exists(os.path.join(fdir, ".git")):
            raise SystemExit(f"✗ .git present in frozen/{repo}")
        if sha256_tree(fdir) != meta["manifest_sha256"]:
            raise SystemExit(f"✗ frozen T0 manifest mismatch: {repo}")
        check_count += 1
        for name in ("arm_a_baseline.json", "arm_b_cy_shadow.json"):
            check_seal(os.path.join(ROOT, "results", repo, name))
            check_count += 1
        bdoc = json.load(open(os.path.join(ROOT, "results", repo, "arm_b_cy_shadow.json")))
        if bdoc.get("fuzzing", {}).get("total_inputs", 0) < 50000:
            raise SystemExit(f"✗ fewer than 50000 inputs: {repo}")
        gate = bdoc.get("reproducer_gate", {})
        if not gate.get("all_verified", False) or gate.get("count") != len(bdoc.get("findings", [])):
            raise SystemExit(f"✗ reproducer gate mismatch: {repo}")
    for rel in PINT_ARTIFACTS:
        check_seal(os.path.join(ROOT, rel))
        check_count += 1
    print(f"✓ checked {check_count} SHA-256 seals/manifests (ground_truth untouched)")

    # Offline reproducer run: sandbox denies network, project .git, and ground_truth.
    denied = [os.path.join(ROOT, "ground_truth"), os.path.join(ROOT, ".git")]
    profile = "(version 1)(allow default)"
    for p in denied:
        esc = p.replace("\\", "\\\\").replace('"', '\\"')
        profile += f'(deny file-read* (subpath "{esc}"))(deny file-write* (subpath "{esc}"))'
    profile += "(deny network*)"
    ran = 0
    for repo in NEW_REPOS:
        bdoc = json.load(open(os.path.join(ROOT, "results", repo, "arm_b_cy_shadow.json")))
        for f in bdoc.get("findings", []):
            rp = f.get("reproducer_script", "")
            if not os.path.isabs(rp):
                rp = os.path.join(ROOT, rp)
            if not os.path.exists(rp):
                rp = os.path.join(ROOT, "results", repo, "reproducers", os.path.basename(f.get("reproducer_script", "")))
            if not os.path.exists(rp):
                raise SystemExit(f"✗ missing reproducer for {repo} {f.get('id')}")
            p = subprocess.run(["/usr/bin/sandbox-exec", "-p", profile, rp],
                               cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if p.returncode != 0 or "REPRODUCED" not in p.stdout:
                raise SystemExit(f"✗ reproducer failed for {repo} {f.get('id')}: rc={p.returncode} out={p.stdout[-300:]} err={p.stderr[-300:]}")
            ran += 1
    print(f"✓ offline sandbox reproducers verified: {ran} (network denied)")
    print("✓ verify_probe_20 PASS")


if __name__ == "__main__":
    main()
