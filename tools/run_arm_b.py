#!/usr/bin/env python3
"""Run Arm B (cy-shadow oracle + differential fuzzer) for one frozen repo.

Fail-closed checks:
  - frozen snapshot must have no .git and must match its sealed SHA-256 manifest
  - ground_truth/ must be locked (mode 000) and denied by sandbox; a probe read
    under the sandbox must fail, otherwise exit 1
  - coyote-apple check must pass
  - coyote-apple revcheck --tol 0 must pass with max_diff == 0.000000
  - fuzzer must exit 0, produce >= 50000 inputs, and verify every reproducer
  - every finding's reproducer is re-run by the orchestrator as a final gate
Writes results/<repo>/arm_b_cy_shadow.json (+ .md, .sha256, reproducers/).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
COYOTE = "/Users/adamclark/coyote-apple/target/release/coyote-apple"
FUZZER = os.path.join(ROOT, "target", "release", "cy-shadow-fuzz")
SANDBOX = "/usr/bin/sandbox-exec"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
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
                entries.append({"path": rel, "type": "file",
                                "size": os.path.getsize(full),
                                "sha256": sha256_file(full)})
    h = hashlib.sha256()
    for e in entries:
        h.update(json.dumps(e, sort_keys=True).encode() + b"\n")
    return h.hexdigest()


def sandbox_profile(deny_paths):
    parts = ["(version 1)(allow default)"]
    for p in deny_paths:
        esc = p.replace("\\", "\\\\").replace('"', '\\"')
        parts.append(f'(deny file-read* (subpath "{esc}"))')
        parts.append(f'(deny file-write* (subpath "{esc}"))')
    parts.append("(deny network*)")
    return "".join(parts)


def run_sandboxed(profile, argv, cwd=None):
    return subprocess.run([SANDBOX, "-p", profile] + argv, cwd=cwd,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--driver-bin", required=True)
    ap.add_argument("--driver-script", required=True)
    ap.add_argument("--cy", required=True)
    ap.add_argument("--min-inputs", type=int, default=50000)
    args = ap.parse_args()
    repo = args.repo
    results_dir = os.path.join(ROOT, "results", repo)
    repro_dir = os.path.join(results_dir, "reproducers")
    frozen_dir = os.path.join(ROOT, "frozen", repo)
    gt_root = os.path.join(ROOT, "ground_truth")
    gt_dir = os.path.join(gt_root, repo)
    meta_path = os.path.join(ROOT, "manifests", f"{repo}.meta.json")
    manifest_path = os.path.join(ROOT, "manifests", f"{repo}.interface.json")
    arm_a_path = os.path.join(results_dir, "arm_a_baseline.json")
    arm_b_json = os.path.join(results_dir, "arm_b_cy_shadow.json")
    arm_b_md = os.path.join(results_dir, "arm_b_cy_shadow.md")

    os.makedirs(repro_dir, exist_ok=True)
    # Ensure ground_truth is locked while Arm B runs.
    os.chmod(gt_root, 0o000)
    deny_paths = [gt_root, gt_dir, os.path.join(ROOT, ".git"),
                  os.path.join(frozen_dir, ".git"), "/tmp/cy_shadow_sweep_staging"]
    profile = sandbox_profile(deny_paths)

    # 1) Frozen snapshot integrity + no git history.
    meta = json.load(open(meta_path))
    if os.path.exists(os.path.join(frozen_dir, ".git")):
        print(f"✗ {repo}: .git present in frozen snapshot", file=sys.stderr)
        return 1
    actual_manifest = sha256_tree(frozen_dir)
    if actual_manifest != meta["manifest_sha256"]:
        print(f"✗ {repo}: frozen snapshot manifest mismatch", file=sys.stderr)
        return 1
    # 2) Ground truth sandbox denial probe must fail.
    probe_target = os.path.join(gt_dir, "GROUND_TRUTH_LOCK.json")
    probe = run_sandboxed(profile, ["/bin/cat", probe_target])
    if probe.returncode == 0:
        print(f"✗ {repo}: anti-contamination gate failed: ground_truth readable under sandbox", file=sys.stderr)
        return 1
    # 3) Oracle static verification: check + revcheck --tol 0.
    t_check = time.time()
    chk = run_sandboxed(profile, [COYOTE, "check", args.cy], cwd=ROOT)
    if chk.returncode != 0 or "— checked" not in chk.stdout:
        print(f"✗ {repo}: coyote check failed: {chk.stdout}\n{chk.stderr}", file=sys.stderr)
        return 1
    rev = run_sandboxed(profile, [COYOTE, "revcheck", args.cy, "--tol", "0", "--json"], cwd=ROOT)
    if rev.returncode != 0:
        print(f"✗ {repo}: revcheck exit {rev.returncode}: {rev.stdout}\n{rev.stderr}", file=sys.stderr)
        return 1
    try:
        rev_obj = json.loads(rev.stdout.strip().splitlines()[-1])
    except Exception as e:
        print(f"✗ {repo}: revcheck JSON parse failed: {e}: {rev.stdout}", file=sys.stderr)
        return 1
    pairs = rev_obj.get("pairs", [])
    if rev_obj.get("verdict") != "pass" or not pairs or any(not p.get("pass") or float(p.get("max_diff", 1)) != 0.0 for p in pairs):
        print(f"✗ {repo}: revcheck must pass with max_diff 0.000000: {rev.stdout}", file=sys.stderr)
        return 1
    pair_name = pairs[0].get("pair", "n/a")
    oracle_verify_seconds = time.time() - t_check
    print(f"[arm-b] {repo}: oracle check+revcheck pass ({pair_name}, max_diff={pairs[0].get('max_diff')}) in {oracle_verify_seconds:.2f}s")

    # 4) Interface extraction guarantee.
    if not os.path.exists(manifest_path):
        print(f"✗ {repo}: missing interface manifest {manifest_path}", file=sys.stderr)
        return 1
    iface = json.load(open(manifest_path))
    api_entries = iface.get("api_surface_stats", {}).get("total_entries", 0)

    # 5) Run generic fuzzer under /usr/bin/time -l for CPU accounting.
    fuzz_cmd = [
        "/usr/bin/time", "-l", FUZZER, "--generic",
        "--repo", repo,
        "--manifest", manifest_path,
        "--cy", args.cy,
        "--driver-bin", args.driver_bin,
        "--driver-script", args.driver_script,
        "--meta", meta_path,
        "--out-json", arm_b_json,
        "--out-md", arm_b_md,
        "--repro-dir", repro_dir,
        "--min-inputs", str(args.min_inputs),
        "--coyote-bin", COYOTE,
        "--check-status", "pass",
        "--revcheck-pair", pair_name,
        "--revcheck-max-diff", "0.000000",
        "--api-entries", str(api_entries),
    ]
    for p in deny_paths:
        fuzz_cmd += ["--deny-read", p]
    t0 = time.time()
    proc = subprocess.run(fuzz_cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    wall_total = time.time() - t0
    if proc.returncode != 0:
        print(f"✗ {repo}: fuzzer failed exit {proc.returncode}", file=sys.stderr)
        print(proc.stdout[-4000:], file=sys.stderr)
        print(proc.stderr[-4000:], file=sys.stderr)
        return 1
    tm = re.search(r"(\d+\.\d+)\s+real\s+(\d+\.\d+)\s+user\s+(\d+\.\d+)\s+sys", proc.stderr)
    cpu_user = float(tm.group(2)) if tm else None
    cpu_sys = float(tm.group(3)) if tm else None
    cpu_total = (cpu_user + cpu_sys) if tm else None

    doc = json.load(open(arm_b_json))
    if doc.get("fuzzing", {}).get("total_inputs", 0) < args.min_inputs:
        print(f"✗ {repo}: fewer than {args.min_inputs} inputs", file=sys.stderr)
        return 1
    doc["timing"] = {
        "oracle_check_wall_seconds": round(oracle_verify_seconds, 3),
        "fuzzer_wall_clock_seconds": doc.get("fuzzing", {}).get("wall_clock_seconds"),
        "incremental_wall_clock_seconds": round(wall_total, 3),
        "cpu_seconds": round(cpu_total, 3) if cpu_total is not None else None,
        "cpu_user_seconds": cpu_user,
        "cpu_sys_seconds": cpu_sys,
        "api_spend_usd": 0.0,
        "external_api_spend_usd": 0.0,
    }
    doc["fuzzing"]["cpu_seconds"] = round(cpu_total, 3) if cpu_total is not None else None
    doc["fuzzing"]["api_spend_usd"] = 0.0
    doc["oracle_verification"]["coyote_check"] = "pass"
    doc["oracle_verification"]["revcheck"] = {
        "pair": pair_name,
        "max_diff": 0.0,
        "verdict": "pass",
        "tol": 0,
    }
    doc["oracle_verification"]["api_surface_entries"] = api_entries
    doc["arm_a_baseline_sealed"] = os.path.exists(arm_a_path + ".sha256")
    # 6) Final independent reproducer gate.
    all_verified = True
    for f in doc.get("findings", []):
        rp = f.get("reproducer_script", "")
        if not rp or not os.path.exists(rp):
            all_verified = False
            continue
        dst_rp = os.path.join(repro_dir, os.path.basename(rp))
        if os.path.abspath(rp) != os.path.abspath(dst_rp):
            shutil.copy2(rp, dst_rp)
            rp = dst_rp
            f["reproducer_script"] = rp
        r = run_sandboxed(profile, [rp])
        if r.returncode != 0 or "REPRODUCED" not in r.stdout:
            print(f"✗ {repo}: reproducer gate failed for {f.get('id')}: {r.stdout} {r.stderr}", file=sys.stderr)
            all_verified = False
    if not all_verified:
        print(f"✗ {repo}: not every finding has a verified standalone reproducer", file=sys.stderr)
        return 1
    doc["reproducer_gate"] = {"all_verified": True, "count": len(doc.get("findings", []))}
    created = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    doc["created_utc"] = created
    with open(arm_b_json, "w") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")
    # Rewrite MD with timing/finding details consistent with final JSON.
    md = [f"# Arm B — cy-shadow verified findings for {repo}\n",
          f"- Snapshot T0: `{doc['snapshot']['source_commit']}` ({doc['snapshot']['date']})",
          f"- Oracle: `{doc['oracle_verification']['kernel']}` — check pass, revcheck tol 0 max_diff 0.000000 pass",
          f"- API surface entries extracted: {api_entries}",
          f"- Total inputs: {doc['fuzzing']['total_inputs']}",
          f"- Divergent inputs: {doc['fuzzing']['divergent_inputs']}",
          f"- Unique minimized findings: {doc['fuzzing']['unique_findings']}",
          f"- Fuzzer wall-clock: {doc['fuzzing']['wall_clock_seconds']:.3f} s",
          f"- Incremental wall-clock: {doc['timing']['incremental_wall_clock_seconds']:.3f} s",
          f"- CPU seconds (user+sys): {doc['timing']['cpu_seconds']}",
          "- External API spend: $0.00\n"]
    for f in doc.get("findings", []):
        md.append(f"## {f['id']} — {f['title']}\n")
        md.append(f"- Root key: `{f['root_key']}`")
        md.append(f"- Input: `{f['input']}`")
        md.append(f"- Legacy output: `{f['legacy_output']}`")
        md.append(f"- Shadow .cy oracle output: `{f['shadow_oracle_output']}`")
        md.append(f"- Violated invariant: {f['violated_invariant']}")
        md.append(f"- Reproducer: `{os.path.join('reproducers', os.path.basename(f['reproducer_script']))}` (sha256 `{f['reproducer_sha256']}`, verified true)")
        md.append(f"- Trigger count: {f['trigger_count']}\n")
    with open(arm_b_md, "w") as f:
        f.write("\n".join(md) + "\n")
    digest = sha256_file(arm_b_json)
    with open(arm_b_json + ".sha256", "w") as f:
        f.write(f"{digest}  {os.path.basename(arm_b_json)}\n")
    print(f"✓ {repo}: Arm B frozen — inputs={doc['fuzzing']['total_inputs']} findings={doc['fuzzing']['unique_findings']} wall={doc['timing']['incremental_wall_clock_seconds']}s cpu={doc['timing']['cpu_seconds']}s sha256={digest[:16]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
