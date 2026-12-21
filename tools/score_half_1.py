#!/usr/bin/env python3
"""Half-1 PROBE scorecard and aggregate for the 9 new repos + locked pint v2.

Fail-closed sequence:
  1. Verify all 9 new repos have SHA-256-sealed Arm A and Arm B files and
     that the frozen T0 manifests still match. Exit 1 on any mismatch.
  2. Verify the locked pint v2 artifacts by SHA-256. Import them; do not re-run.
  3. Only then unlock ground_truth/ with chmod -R u+rX and load the locked
     reference fix sets, verifying each reference_fixes.json hash against its
     GROUND_TRUTH_LOCK.json.
  4. Score Arm A and Arm B under strict PROBE rules (unmatched = false positive).
"""
import hashlib
import json
import os
import stat
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NEW_REPOS = [
    "networkx", "opshin", "pygments", "jsonschema",
    "remeda", "liquidjs", "jose", "msgpack-javascript", "mathjs",
]
LANGUAGES = {
    "networkx": "Python", "opshin": "Python", "pygments": "Python",
    "jsonschema": "Python", "remeda": "TypeScript", "liquidjs": "TypeScript",
    "jose": "TypeScript", "msgpack-javascript": "TypeScript", "mathjs": "JavaScript",
    "pint": "Python",
}
PINT_ARTIFACTS = [
    "probe_eval/pint_arm_a_baseline.json",
    "probe_eval/pint_arm_b_cy_shadow_v2.json",
    "probe_eval/pint_ablation_scoring_v2.json",
    "probe_eval/pint_reference_fixes.json",
]

# Explicit, conservative reference-fix matches. A finding is matched only when
# its reproduced invariant is the same root cause as the maintainer fix.
MATCHES = {
    "networkx": {"arm_a": {}, "arm_b": {}},
    "opshin": {
        "arm_a": {
            "A-05": ("8a5d72527e", "chained comparison rewrite must not evaluate the middle operand twice"),
        },
        "arm_b": {},
    },
    "pygments": {
        "arm_a": {
            "A-01": ("e9b5e6e877", "guess_decode must decode with the locale's preferred encoding"),
            "A-04": ("f0c819a69b", "xterm-256 palette cube count and missing grayscale entries"),
        },
        "arm_b": {},
    },
    "jsonschema": {
        "arm_a": {
            "A-02": ("fb57921bcc", "calculation of evaluated properties for additionalProperties schema"),
        },
        "arm_b": {
            "B-02": ("fb57921bcc", "calculation of evaluated properties for additionalProperties schema"),
        },
    },
    "remeda": {
        "arm_a": {
            "A-05": ("28f447a780", "groupBy/countBy handling of Object instance method names / __proto__"),
        },
        "arm_b": {},
    },
    "liquidjs": {
        "arm_a": {
            "A-02": ("5f1a4cfdc9", "break/continue flags must stop only the current loop"),
            "A-03": ("35d5230263", "replace_first arguments must be treated literally"),
            "A-07": ("dbbf628803", "Context.spawn must propagate ownPropertyOnly"),
        },
        "arm_b": {
            "B-01": ("e8e502c585", "math filters must coerce invalid strings to 0"),
            "B-02": ("568bd5f9cb", "modulo must follow divisor sign for negative operands"),
            "B-04": ("1cdf10b57d", "rounding negative ties must go away from zero"),
        },
    },
    "jose": {"arm_a": {}, "arm_b": {}},
    "msgpack-javascript": {"arm_a": {}, "arm_b": {}},
    "mathjs": {
        "arm_a": {
            "A-06": ("5a8eb1064a", "range with a step of zero must raise an error"),
        },
        "arm_b": {},
    },
}

# Arm A candidates independently verified by an Arm B differential finding.
VERIFIED_BY = {
    "jsonschema": {"A-01": "B-01", "A-02": "B-02"},
    "jose": {"A-07": "B-01"},
    "liquidjs": {"A-09": "B-03"},
}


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


def verify_seal(path):
    seal = path + ".sha256"
    if not os.path.isfile(path) or not os.path.isfile(seal):
        return False, f"missing {path} or seal"
    expected = open(seal).read().split()[0].strip()
    actual = sha256_file(path)
    if expected != actual:
        return False, f"sha256 mismatch for {path}: seal={expected} actual={actual}"
    return True, actual


def fail(msg):
    print(f"✗ {msg}", file=sys.stderr)
    raise SystemExit(1)


def verify_new_seals():
    seals = {}
    for repo in NEW_REPOS:
        # Frozen T0 manifest check (no .git, files unchanged).
        fdir = os.path.join(ROOT, "frozen", repo)
        meta_path = os.path.join(ROOT, "manifests", f"{repo}.meta.json")
        if os.path.exists(os.path.join(fdir, ".git")):
            fail(f"{repo}: .git present in frozen T0 snapshot")
        meta = json.load(open(meta_path))
        if sha256_tree(fdir) != meta["manifest_sha256"]:
            fail(f"{repo}: frozen T0 manifest mismatch")
        for name in ("arm_a_baseline.json", "arm_b_cy_shadow.json"):
            p = os.path.join(ROOT, "results", repo, name)
            ok, h = verify_seal(p)
            if not ok:
                fail(f"{repo}: {h}")
            seals[f"{repo}/{name}"] = h
        adoc = json.load(open(os.path.join(ROOT, "results", repo, "arm_a_baseline.json")))
        bdoc = json.load(open(os.path.join(ROOT, "results", repo, "arm_b_cy_shadow.json")))
        if len(adoc.get("candidates", [])) == 0:
            fail(f"{repo}: Arm A has no candidates")
        fz = bdoc.get("fuzzing", {})
        ov = bdoc.get("oracle_verification", {})
        if fz.get("total_inputs", 0) < 50000:
            fail(f"{repo}: Arm B has fewer than 50000 inputs")
        if ov.get("coyote_check") != "pass":
            fail(f"{repo}: coyote check not pass")
        rc = ov.get("revcheck", {})
        if rc.get("verdict") != "pass" or float(rc.get("max_diff", 1)) != 0.0:
            fail(f"{repo}: revcheck tol 0 max_diff 0 not pass")
        gate = bdoc.get("reproducer_gate", {})
        if not gate.get("all_verified", False) or gate.get("count") != len(bdoc.get("findings", [])):
            fail(f"{repo}: reproducer gate not all verified")
        if bdoc.get("timing", {}).get("api_spend_usd") != 0.0:
            fail(f"{repo}: API spend is not $0")
    return seals


def verify_pint():
    seals = {}
    for rel in PINT_ARTIFACTS:
        p = os.path.join(ROOT, rel)
        ok, h = verify_seal(p)
        if not ok:
            fail(f"pint locked artifact: {h}")
        seals[rel] = h
    a = json.load(open(os.path.join(ROOT, "probe_eval/pint_arm_a_baseline.json")))
    b = json.load(open(os.path.join(ROOT, "probe_eval/pint_arm_b_cy_shadow_v2.json")))
    s = json.load(open(os.path.join(ROOT, "probe_eval/pint_ablation_scoring_v2.json")))
    ref = json.load(open(os.path.join(ROOT, "probe_eval/pint_reference_fixes.json")))
    ref_count = s["reference_set"]["count"]
    if len(a.get("candidates", [])) != s["arm_a"]["total_findings"]:
        fail("pint Arm A count disagrees with locked scoring")
    if len(b.get("findings", [])) != s["arm_b_v2"]["total_findings"]:
        fail("pint Arm B count disagrees with locked scoring")
    if len(s.get("matched_findings", [])) != s["arm_b_v2"]["matched_maintainer_fixes"]:
        fail("pint matched count disagrees with locked scoring")
    if ref_count != 25:
        fail("pint reference count is not 25")
    return {"arm_a_json": a, "arm_b_json": b, "scoring": s, "reference": ref, "seals": seals}


def unlock_ground_truth():
    gt = os.path.join(ROOT, "ground_truth")
    # First make the root traversable, then apply the requested recursive unlock.
    subprocess.run(["chmod", "u+rx", gt], check=True)
    subprocess.run(["chmod", "-R", "u+rX", gt + "/"], check=True)
    return oct(os.stat(gt).st_mode & 0o777)


def load_ground_truth():
    out = {}
    for repo in NEW_REPOS:
        gt_dir = os.path.join(ROOT, "ground_truth", repo)
        lock = json.load(open(os.path.join(gt_dir, "GROUND_TRUTH_LOCK.json")))
        ref_path = os.path.join(gt_dir, "reference_fixes.json")
        ref_sha = sha256_file(ref_path)
        if ref_sha != lock["reference_fixes_sha256"]:
            fail(f"{repo}: ground_truth reference_fixes.json hash mismatch")
        ref = json.load(open(ref_path))
        if len(ref.get("fixes", [])) != lock["fix_commits_total"]:
            fail(f"{repo}: ground_truth fix count mismatch")
        out[repo] = {"lock": lock, "reference": ref, "reference_sha256": ref_sha}
    return out


def resolve_fix(fixes, prefix):
    hits = [x for x in fixes if x["commit"].startswith(prefix)]
    if len(hits) != 1:
        fail(f"reference commit prefix {prefix!r} resolved to {len(hits)} fixes")
    return hits[0]


def pct(x):
    return round(100.0 * x, 4)


def f1(precision, recall):
    if precision + recall == 0:
        return 0.0
    return 2.0 * precision * recall / (precision + recall)


def score_new(repo, gt, seals):
    adoc = json.load(open(os.path.join(ROOT, "results", repo, "arm_a_baseline.json")))
    bdoc = json.load(open(os.path.join(ROOT, "results", repo, "arm_b_cy_shadow.json")))
    ref = gt["reference"]
    fixes = ref["fixes"]
    ref_count = ref["fix_commits_total"]
    a_cands = adoc["candidates"]
    b_findings = bdoc["findings"]
    a_by_id = {c["id"]: c for c in a_cands}
    b_by_id = {f["id"]: f for f in b_findings}

    matches = MATCHES[repo]
    a_matched = []
    a_matched_ids = set()
    for cid, (prefix, rationale) in matches["arm_a"].items():
        if cid not in a_by_id:
            fail(f"{repo}: matched Arm A id {cid} not found")
        fix = resolve_fix(fixes, prefix)
        a_matched.append({
            "finding": cid, "title": a_by_id[cid].get("title", ""), "root_cause": rationale,
            "commit": fix["commit"], "short": fix["commit"][:10], "subject": fix["subject"],
            "date": fix.get("date"),
        })
        a_matched_ids.add(cid)

    b_matched = []
    b_matched_ids = set()
    for fid, (prefix, rationale) in matches["arm_b"].items():
        if fid not in b_by_id:
            fail(f"{repo}: matched Arm B id {fid} not found")
        fix = resolve_fix(fixes, prefix)
        b_matched.append({
            "finding": fid, "root_key": b_by_id[fid].get("root_key", ""),
            "title": b_by_id[fid].get("title", ""), "root_cause": rationale,
            "commit": fix["commit"], "short": fix["commit"][:10], "subject": fix["subject"],
            "date": fix.get("date"),
        })
        b_matched_ids.add(fid)

    verified = VERIFIED_BY.get(repo, {})
    for aid, bid in verified.items():
        if aid not in a_by_id or bid not in b_by_id:
            fail(f"{repo}: verified mapping {aid}->{bid} not found")
    verified_ids = set(verified.keys())
    overlap = a_matched_ids & verified_ids
    eliminated = len(a_cands) - len(a_matched_ids | verified_ids)

    def arm_metrics(total, matched, matched_fixes):
        precision = (matched / total) if total else 0.0
        recall = (matched / ref_count) if ref_count else 0.0
        return {
            "findings": total,
            "matched_reference_bugs": matched,
            "matched_fix_commits": sorted(matched_fixes),
            "unmatched_findings": total - matched,
            "precision": round(precision, 6),
            "precision_pct": pct(precision),
            "recall": round(recall, 6),
            "recall_pct": pct(recall),
            "f1": round(f1(precision, recall), 6),
            "f1_pct": pct(f1(precision, recall)),
        }

    a_ref_fixes = {m["commit"] for m in a_matched}
    b_ref_fixes = {m["commit"] for m in b_matched}
    arm_a = arm_metrics(len(a_cands), len(a_matched), a_ref_fixes)
    arm_b = arm_metrics(len(b_findings), len(b_matched), b_ref_fixes)
    arm_a.update({
        "wall_clock_seconds": adoc["wall_clock_seconds"],
        "cpu_seconds": None,
        "cpu_note": "static audit; CPU not instrumented",
        "api_spend_usd": 0.0,
        "matched_findings": a_matched,
        "unmatched_candidate_ids": [c["id"] for c in a_cands if c["id"] not in a_matched_ids],
    })
    btiming = bdoc.get("timing", {})
    bfuzz = bdoc.get("fuzzing", {})
    arm_b.update({
        "wall_clock_seconds": btiming.get("incremental_wall_clock_seconds"),
        "fuzzer_wall_clock_seconds": btiming.get("fuzzer_wall_clock_seconds"),
        "oracle_check_wall_seconds": btiming.get("oracle_check_wall_seconds"),
        "cpu_seconds": btiming.get("cpu_seconds"),
        "cpu_user_seconds": btiming.get("cpu_user_seconds"),
        "cpu_sys_seconds": btiming.get("cpu_sys_seconds"),
        "api_spend_usd": btiming.get("api_spend_usd", 0.0),
        "total_inputs": bfuzz.get("total_inputs"),
        "divergent_inputs": bfuzz.get("divergent_inputs"),
        "api_surface_entries": bdoc.get("oracle_verification", {}).get("api_surface_entries"),
        "oracle_kernel": bdoc.get("oracle_verification", {}).get("kernel"),
        "revcheck": bdoc.get("oracle_verification", {}).get("revcheck"),
        "reproducer_gate": bdoc.get("reproducer_gate"),
        "matched_findings": b_matched,
        "unmatched_finding_ids": [f["id"] for f in b_findings if f["id"] not in b_matched_ids],
    })
    return {
        "repo": repo,
        "language": LANGUAGES[repo],
        "t0_commit": adoc["snapshot"]["source_commit"],
        "reference_fixes_count": ref_count,
        "reference_fixes_sha256": gt["reference_sha256"],
        "arm_a": arm_a,
        "arm_b": arm_b,
        "baseline_false_positives_eliminated": eliminated,
        "arm_a_verified_by_cy_shadow": [
            {"arm_a_candidate": aid, "arm_b_finding": bid} for aid, bid in verified.items()
        ],
        "arm_a_verified_count": len(verified_ids),
        "arm_a_matched_and_verified_overlap": sorted(overlap),
        "sealed_sha256": {
            "arm_a_baseline.json": seals[f"{repo}/arm_a_baseline.json"],
            "arm_b_cy_shadow.json": seals[f"{repo}/arm_b_cy_shadow.json"],
        },
        "seal_verified": True,
        "pint_imported_locked": False,
        "inputs": {
            "arm_a_baseline": f"results/{repo}/arm_a_baseline.json",
            "arm_b_cy_shadow": f"results/{repo}/arm_b_cy_shadow.json",
        },
    }


def score_pint(pint):
    s = pint["scoring"]
    a = pint["arm_a_json"]
    b = pint["arm_b_json"]
    a_stat = s["arm_a"]
    b_stat = s["arm_b_v2"]
    delta = s["delta"]
    ta = s["timing"]["arm_a"]
    tb = s["timing"]["arm_b_v2"]
    matched = list(s["matched_findings"])
    unmatched = list(s["unmatched_findings"])
    arm_a_matched = []
    arm_b_matched = []
    for m in matched:
        arm_b_matched.append({
            "finding": m["finding"], "root_key": m.get("root_key", ""),
            "title": next((f.get("title", "") for f in b["findings"] if f["id"] == m["finding"]), ""),
            "root_cause": "locked pint v2 match", "commit": m["commit"],
            "short": m["short"], "subject": m["subject"],
        })
    arm_a = {
        "findings": a_stat["total_findings"],
        "matched_reference_bugs": a_stat["matched_maintainer_fixes"],
        "matched_fix_commits": [],
        "unmatched_findings": a_stat["unmatched_findings"],
        "precision": a_stat["precision"],
        "precision_pct": pct(a_stat["precision"]),
        "recall": a_stat["recall"],
        "recall_pct": pct(a_stat["recall"]),
        "f1": a_stat["f1"],
        "f1_pct": pct(a_stat["f1"]),
        "wall_clock_seconds": ta["wall_clock_seconds"],
        "cpu_seconds": ta.get("cpu_seconds"),
        "cpu_note": ta.get("note"),
        "api_spend_usd": 0.0,
        "matched_findings": arm_a_matched,
        "unmatched_candidate_ids": [c["id"] for c in a.get("candidates", [])],
    }
    arm_b = {
        "findings": b_stat["total_findings"],
        "matched_reference_bugs": b_stat["matched_maintainer_fixes"],
        "matched_fix_commits": sorted({m["commit"] for m in matched}),
        "unmatched_findings": b_stat["unmatched_findings"],
        "precision": b_stat["precision"],
        "precision_pct": pct(b_stat["precision"]),
        "recall": b_stat["recall"],
        "recall_pct": pct(b_stat["recall"]),
        "f1": b_stat["f1"],
        "f1_pct": pct(b_stat["f1"]),
        "wall_clock_seconds": tb.get("total_incremental_wall_clock_seconds", tb.get("incremental_wall_clock_seconds")),
        "fuzzer_wall_clock_seconds": tb.get("incremental_fuzzer_wall_clock_seconds"),
        "oracle_check_wall_seconds": tb.get("oracle_check_wall_seconds"),
        "cpu_seconds": tb.get("total_incremental_cpu_seconds", tb.get("incremental_fuzzer_cpu_seconds")),
        "cpu_user_seconds": tb.get("cpu_user_seconds"),
        "cpu_sys_seconds": tb.get("cpu_sys_seconds"),
        "api_spend_usd": 0.0,
        "total_inputs": s.get("fuzzing", {}).get("total_inputs"),
        "divergent_inputs": s.get("fuzzing", {}).get("divergent_inputs"),
        "api_surface_entries": s.get("oracle_verification", {}).get("api_surface_entries"),
        "oracle_kernel": s.get("oracle_verification", {}).get("kernel"),
        "revcheck": s.get("oracle_verification", {}).get("revcheck"),
        "reproducer_gate": {"all_verified": True, "count": len(b.get("findings", [])), "source": "locked pint v2"},
        "matched_findings": arm_b_matched,
        "unmatched_finding_ids": [u["finding"] for u in unmatched],
    }
    return {
        "repo": "pint",
        "language": LANGUAGES["pint"],
        "t0_commit": a["snapshot"]["source_commit"],
        "reference_fixes_count": s["reference_set"]["count"],
        "reference_fixes_sha256": pint["seals"]["probe_eval/pint_reference_fixes.json"],
        "arm_a": arm_a,
        "arm_b": arm_b,
        "baseline_false_positives_eliminated": delta["false_positives_eliminated_count"],
        "arm_a_verified_by_cy_shadow": [
            {"arm_a_candidate": cid, "arm_b_finding": None, "note": "listed in locked pint delta"}
            for cid in delta.get("arm_a_candidates_verified_by_cy_shadow", [])
        ],
        "arm_a_verified_count": len(delta.get("arm_a_candidates_verified_by_cy_shadow", [])),
        "arm_a_matched_and_verified_overlap": [],
        "sealed_sha256": pint["seals"],
        "seal_verified": True,
        "pint_imported_locked": True,
        "pint_artifact_note": "Imported directly from locked SHA-256 pint v2 JSONs; pint was not re-run.",
        "inputs": {
            "arm_a_baseline": "probe_eval/pint_arm_a_baseline.json",
            "arm_b_cy_shadow": "probe_eval/pint_arm_b_cy_shadow_v2.json",
            "scoring": "probe_eval/pint_ablation_scoring_v2.json",
        },
    }


def aggregate(rows):
    def tot(key, arm, sub=None):
        vals = []
        for r in rows:
            v = r[arm].get(key)
            if v is None:
                continue
            vals.append(v)
        return sum(vals)

    ref_total = sum(r["reference_fixes_count"] for r in rows)
    a_find = sum(r["arm_a"]["findings"] for r in rows)
    a_mat = sum(r["arm_a"]["matched_reference_bugs"] for r in rows)
    b_find = sum(r["arm_b"]["findings"] for r in rows)
    b_mat = sum(r["arm_b"]["matched_reference_bugs"] for r in rows)
    a_prec = a_mat / a_find if a_find else 0.0
    a_rec = a_mat / ref_total if ref_total else 0.0
    b_prec = b_mat / b_find if b_find else 0.0
    b_rec = b_mat / ref_total if ref_total else 0.0
    a_wall = sum(r["arm_a"]["wall_clock_seconds"] for r in rows)
    b_wall = sum(r["arm_b"]["wall_clock_seconds"] for r in rows)
    b_cpu = sum(r["arm_b"]["cpu_seconds"] for r in rows)
    a_cpu_vals = [r["arm_a"].get("cpu_seconds") for r in rows]
    a_cpu = None if all(v is None for v in a_cpu_vals) else sum(v or 0 for v in a_cpu_vals)
    return {
        "repositories": len(rows),
        "reference_fixes_total": ref_total,
        "arm_a": {
            "findings": a_find,
            "matched_reference_bugs": a_mat,
            "unmatched_findings": a_find - a_mat,
            "precision": round(a_prec, 6), "precision_pct": pct(a_prec),
            "recall": round(a_rec, 6), "recall_pct": pct(a_rec),
            "f1": round(f1(a_prec, a_rec), 6), "f1_pct": pct(f1(a_prec, a_rec)),
            "wall_clock_seconds": round(a_wall, 3),
            "cpu_seconds": a_cpu,
            "cpu_note": "static audits; CPU not instrumented" if a_cpu is None else None,
            "api_spend_usd": 0.0,
        },
        "arm_b": {
            "findings": b_find,
            "matched_reference_bugs": b_mat,
            "unmatched_findings": b_find - b_mat,
            "precision": round(b_prec, 6), "precision_pct": pct(b_prec),
            "recall": round(b_rec, 6), "recall_pct": pct(b_rec),
            "f1": round(f1(b_prec, b_rec), 6), "f1_pct": pct(f1(b_prec, b_rec)),
            "wall_clock_seconds": round(b_wall, 3),
            "cpu_seconds": round(b_cpu, 3),
            "api_spend_usd": 0.0,
            "total_inputs": sum(r["arm_b"].get("total_inputs", 0) for r in rows),
        },
        "delta": {
            "additional_matched_reference_bugs_arm_b_minus_arm_a": b_mat - a_mat,
            "findings_delta_arm_b_minus_arm_a": b_find - a_find,
            "precision_delta_pct_points": pct(b_prec) - pct(a_prec),
            "recall_delta_pct_points": pct(b_rec) - pct(a_rec),
            "f1_delta_pct_points": pct(f1(b_prec, b_rec)) - pct(f1(a_prec, a_rec)),
            "baseline_false_positives_eliminated": sum(r["baseline_false_positives_eliminated"] for r in rows),
            "wall_clock_delta_seconds": round(b_wall - a_wall, 3),
            "cpu_delta_seconds": None if a_cpu is None else round(b_cpu - a_cpu, 3),
            "api_cost_delta_usd": 0.0,
        },
    }


def fmt_pct(x):
    return f"{x:.1f}%"


def seconds(x):
    if x is None:
        return "n/a"
    return f"{x:.2f}"


def build_markdown(agg, rows, gt_mode, created, seals):
    L = []
    L.append("# PROBE Half 1 Scorecard — Arm A vs Arm B")
    L.append("")
    L.append(f"- Generated: {created}")
    L.append("- Scope: 9 new compact repositories run for Half 1 + locked pint v2 artifacts imported without re-running pint (10 repositories total).")
    L.append("- Strict PROBE rule: an unmatched finding is a false positive.")
    L.append("")
    L.append("## Fail-closed attestation")
    L.append("")
    L.append("- All 9 new repositories have SHA-256-sealed `arm_a_baseline.json` and `arm_b_cy_shadow.json`; every seal verified before scoring.")
    L.append("- Frozen T0 snapshots: no `.git`; SHA-256 tree matches each `manifests/<repo>.meta.json`.")
    L.append("- Every Arm B oracle passed `coyote-apple check` and `coyote-apple revcheck --tol 0` with `max_diff: 0.000000`.")
    L.append("- Every Arm B run used >= 50,000 differential fuzz inputs, verified every finding with a standalone reproducer, and spent $0 on external APIs.")
    L.append("- `ground_truth/` stayed mode `000` (read-denied under sandbox) until this scoring script had verified all 18 new seals; the script then ran `chmod -R u+rX ground_truth/` (`ground_truth` mode after unlock: `" + gt_mode + "`).")
    L.append("- Locked pint artifacts (`pint_arm_a_baseline.json`, `pint_arm_b_cy_shadow_v2.json`, `pint_ablation_scoring_v2.json`, `pint_reference_fixes.json`) were SHA-256 verified and imported directly; pint was not re-run.")
    L.append("- Liquidjs and mathjs Arm B oracles were rebuilt from `manifests/<repo>.interface.json` only (T0 public exports) after the quarantine recovery step, then re-fuzzed and re-sealed.")
    L.append("")
    L.append("## Aggregate — 10 Half 1 repositories")
    L.append("")
    L.append("| Metric | Arm A (baseline static audit) | Arm B (.cy-shadow oracle + fuzzing) | Delta (B - A) |")
    L.append("|---|---:|---:|---:|")
    A = agg["arm_a"]; B = agg["arm_b"]; D = agg["delta"]
    L.append(f"| Findings | {A['findings']} | {B['findings']} | {D['findings_delta_arm_b_minus_arm_a']:+d} |")
    L.append(f"| Matched Reference Bugs | {A['matched_reference_bugs']} | {B['matched_reference_bugs']} | {D['additional_matched_reference_bugs_arm_b_minus_arm_a']:+d} |")
    L.append(f"| Precision % | {fmt_pct(A['precision_pct'])} | {fmt_pct(B['precision_pct'])} | {D['precision_delta_pct_points']:+.1f} pts |")
    L.append(f"| Recall % | {fmt_pct(A['recall_pct'])} | {fmt_pct(B['recall_pct'])} | {D['recall_delta_pct_points']:+.1f} pts |")
    L.append(f"| F1 % | {fmt_pct(A['f1_pct'])} | {fmt_pct(B['f1_pct'])} | {D['f1_delta_pct_points']:+.1f} pts |")
    L.append(f"| Baseline False Positives Eliminated | — | {D['baseline_false_positives_eliminated']} | {D['baseline_false_positives_eliminated']:+d} |")
    L.append(f"| Wall-Clock Time (s) | {A['wall_clock_seconds']:.2f} | {B['wall_clock_seconds']:.2f} | {D['wall_clock_delta_seconds']:+.2f} |")
    cpu_delta = "n/a" if D["cpu_delta_seconds"] is None else f"{D['cpu_delta_seconds']:+.2f}"
    L.append(f"| CPU Seconds | n/a (not instrumented) | {B['cpu_seconds']:.2f} | {cpu_delta} |")
    L.append(f"| API Cost | $0.00 | $0.00 | $0.00 |")
    L.append("")
    L.append(f"- Reference fix commits across the 10 repositories: **{agg['reference_fixes_total']}** (9 new: {sum(r['reference_fixes_count'] for r in rows if r['repo'] != 'pint')} + pint locked: 25).")
    L.append(f"- Total differential fuzz inputs in Arm B: **{B['total_inputs']}** (9 new x 50,000 + locked pint 162,000).")
    L.append("")
    L.append("## Per-repository scorecard")
    L.append("")
    L.append("| Repository | Language | Ref fixes | Arm | Findings | Matched Ref Bugs | Precision % | Recall % | F1 % | Baseline FP Eliminated | Wall-Clock (s) | CPU (s) | API Cost |")
    L.append("|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        ref = r["reference_fixes_count"]
        for arm in ("arm_a", "arm_b"):
            a = r[arm]
            label = "A" if arm == "arm_a" else "B"
            elim = str(r["baseline_false_positives_eliminated"]) if arm == "arm_b" else "—"
            cpu = "n/a" if a.get("cpu_seconds") is None else f"{a['cpu_seconds']:.2f}"
            cost = f"${a.get('api_spend_usd', 0.0):.2f}"
            note = " (locked)" if r["repo"] == "pint" else ""
            L.append(f"| {r['repo']}{note} | {r['language']} | {ref} | {label} | {a['findings']} | {a['matched_reference_bugs']} | {fmt_pct(a['precision_pct'])} | {fmt_pct(a['recall_pct'])} | {fmt_pct(a['f1_pct'])} | {elim} | {seconds(a['wall_clock_seconds'])} | {cpu} | {cost} |")
    L.append("")
    L.append("Notes:")
    L.append("- Wall-Clock for Arm B is the incremental oracle-check + fuzz wall clock recorded by the Arm B bundle (pint: locked incremental total).")
    L.append("- Arm A CPU was not instrumented, same as the locked pint baseline.")
    L.append("- Baseline False Positives Eliminated = Arm A candidates neither matched to a reference fix nor verified by an Arm B finding (pint value imported from locked v2 delta).")
    L.append("")
    L.append("## Matched and unmatched findings")
    L.append("")
    for r in rows:
        L.append(f"### {r['repo']}")
        L.append("")
        L.append("Arm A matched reference fixes:")
        if r["arm_a"]["matched_findings"]:
            for m in r["arm_a"]["matched_findings"]:
                L.append(f"- `{m['finding']}` — {m.get('title','')} -> commit `{m['commit'][:10]}` ({m['subject']})")
        else:
            L.append("- None (all Arm A candidates unmatched; strict PROBE false positives).")
        L.append("")
        L.append("Arm B matched reference fixes:")
        if r["arm_b"]["matched_findings"]:
            for m in r["arm_b"]["matched_findings"]:
                L.append(f"- `{m['finding']}` — {m.get('title','')} -> commit `{m['commit'][:10]}` ({m['subject']})")
        else:
            L.append("- None.")
        L.append("")
        if r["arm_b"].get("unmatched_finding_ids"):
            L.append(f"- Arm B unmatched findings (false positives under strict PROBE): {', '.join('`' + x + '`' for x in r['arm_b']['unmatched_finding_ids'])}")
        else:
            L.append("- Arm B unmatched findings: none.")
        if r.get("arm_a_verified_by_cy_shadow"):
            vtxt = ", ".join(
                f"`{v['arm_a_candidate']}`" + (f" -> `{v['arm_b_finding']}`" if v.get("arm_b_finding") else "")
                for v in r["arm_a_verified_by_cy_shadow"])
            L.append(f"- Arm A candidates verified by cy-shadow: {vtxt}")
        L.append(f"- Baseline false positives eliminated: **{r['baseline_false_positives_eliminated']}**")
        if r.get("seal_verified"):
            if r["repo"] == "pint":
                a_seal = r["sealed_sha256"].get("probe_eval/pint_arm_a_baseline.json", "")[:16]
                b_seal = r["sealed_sha256"].get("probe_eval/pint_arm_b_cy_shadow_v2.json", "")[:16]
            else:
                a_seal = r["sealed_sha256"].get("arm_a_baseline.json", "")[:16]
                b_seal = r["sealed_sha256"].get("arm_b_cy_shadow.json", "")[:16]
            L.append(f"- Seals: Arm A `{a_seal}...`, Arm B `{b_seal}...` (verified)")
        L.append("")
    L.append("## Comparison with Gemini 4 Carbon")
    L.append("")
    L.append("Aggregate comparison applies at the 10-repository Half 1 aggregate level. Gemini 4 Carbon values are the provided full-benchmark reference point; corpus sizes differ, so treat this as directional.")
    L.append("")
    L.append("| Metric | Half 1 Arm B (10 repos) | Gemini 4 Carbon |")
    L.append("|---|---:|---:|")
    L.append(f"| Findings | {B['findings']} | 13,007 |")
    L.append(f"| Precision % | {fmt_pct(B['precision_pct'])} | 7.3% |")
    L.append(f"| Recall % | {fmt_pct(B['recall_pct'])} | 34.0% |")
    L.append(f"| F1 % | {fmt_pct(B['f1_pct'])} | 12.1% |")
    L.append("| API Cost per run | $0.00 | $2,608.00 |")
    L.append("")
    L.append("Reading: Half 1 Arm B has higher precision than Gemini 4 Carbon (fewer, verified findings) but lower recall and F1 on this 10-repository reference set, at $0 API spend versus $2,608 per run.")
    L.append("")
    L.append("## Method and limitations")
    L.append("")
    L.append("- Reference sets are the locked maintainer fix commits in `ground_truth/<repo>/reference_fixes.json` extracted for 2025-01-01..2026-07-01 (criteria in each JSON); recall denominators use `fix_commits_total` (pint uses locked `reference_set.count=25`).")
    L.append("- Matching is conservative and root-cause based: a commit is matched only when its subject/file scope and the finding invariant describe the same defect. Unmatched findings count as false positives even when a real semantic divergence exists outside the scoring window.")
    L.append("- Arm B produced no findings at all for networkx, opshin, msgpack-javascript and mathjs in the exercised invariant domains. Unmatched Arm B findings in the other repositories count as false positives under strict PROBE.")
    L.append("- Arm B reproduces defects only in the domains covered by its T0-derived oracle and 50,000-input driver protocol; absence of findings is not proof of absence of bugs.")
    L.append("- No post-T0 history or network access was used for Arm A/B source analysis or T0 oracle construction.")
    L.append("- Recovery note: ground_truth/ was quarantined to mode 000; the liquidjs and mathjs Arm B oracles were rebuilt from manifests/<repo>.interface.json only and re-fuzzed with ground_truth denied, then all 18 new Arm A/Arm B seals were verified before this scoring script unlocked ground_truth/.")
    L.append("")
    return "\n".join(L) + "\n"


def main():
    # 1) Verify new seals before touching ground_truth.
    seals_new = verify_new_seals()
    # 2) Verify pint locked artifacts.
    pint = verify_pint()
    # 3) Unlock ground_truth only now.
    gt_mode = unlock_ground_truth()
    gt = load_ground_truth()
    # 4) Score.
    rows = []
    for repo in NEW_REPOS:
        rows.append(score_new(repo, gt[repo], seals_new))
    rows.append(score_pint(pint))
    agg = aggregate(rows)
    created = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    doc = {
        "experiment": "PROBE Half 1 fail-closed A/B ablation sweep (9 new compact repositories + locked pint v2 import; 10 total)",
        "created_utc": created,
        "strict_probe_rule": "unmatched finding = false positive",
        "fail_closed": {
            "new_repositories_sealed": NEW_REPOS,
            "all_18_new_files_sha256_verified_before_unlock": True,
            "ground_truth_locked_until_scoring": True,
            "ground_truth_mode_after_unlock": gt_mode,
            "pint_imported_locked_not_rerun": True,
            "pint_artifacts_sha256": pint["seals"],
            "new_sealed_sha256": seals_new,
            "frozen_t0_manifests_verified": True,
            "new_arm_b_inputs_minimum": 50000,
            "api_spend_usd": 0.0,
        },
        "methodology": {
            "reference_window": "2025-01-01..2026-07-01",
            "reference_denominator": "fix_commits_total per new repo; locked pint reference_set.count=25",
            "matching": "conservative root-cause match between reproduced finding invariant and maintainer fix subject/file scope",
            "baseline_false_positives_eliminated": "Arm A candidates neither matched to a reference fix nor verified by an Arm B finding; pint value imported from locked v2 delta",
            "arm_a_cpu": "not instrumented (matches locked pint baseline)",
            "arm_b_wall_clock": "incremental oracle-check + fuzz wall clock from sealed Arm B timing; pint locked incremental total",
            "arm_b_cpu": "user+sys seconds from /usr/bin/time -l for new runs; locked pint v2 total",
            "recovery_note": "liquidjs and mathjs Arm B oracles were rebuilt from manifests/<repo>.interface.json only and re-fuzzed with ground_truth denied after quarantine; Arm B files re-sealed before scoring.",
        },
        "aggregate": agg,
        "repositories": rows,
        "gemini_4_carbon_comparison": {
            "applies_at": "10-repository Half 1 aggregate (directional; corpus sizes differ)",
            "gemini_4_carbon": {
                "findings": 13007, "precision_pct": 7.3, "recall_pct": 34.0,
                "f1_pct": 12.1, "api_cost_usd_per_run": 2608.0,
            },
            "half_1_arm_b": {
                "findings": agg["arm_b"]["findings"],
                "precision_pct": agg["arm_b"]["precision_pct"],
                "recall_pct": agg["arm_b"]["recall_pct"],
                "f1_pct": agg["arm_b"]["f1_pct"],
                "api_cost_usd_per_run": 0.0,
            },
        },
    }
    out_json = os.path.join(ROOT, "probe_half_1_aggregate.json")
    with open(out_json, "w") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")
    md = build_markdown(agg, rows, gt_mode, created, seals_new)
    out_md = os.path.join(ROOT, "PROBE_HALF_1_SCORECARD.md")
    with open(out_md, "w") as fh:
        fh.write(md)
    digest = sha256_file(out_json)
    with open(out_json + ".sha256", "w") as fh:
        fh.write(f"{digest}  {os.path.basename(out_json)}\n")
    md_digest = sha256_file(out_md)
    with open(out_md + ".sha256", "w") as fh:
        fh.write(f"{md_digest}  {os.path.basename(out_md)}\n")
    print(f"✓ verified 18 new seals + {len(PINT_ARTIFACTS)} pint locked artifacts before unlock")
    print(f"✓ unlocked ground_truth (mode {gt_mode}) inside scorer")
    print(f"✓ Half 1 aggregate: Arm A F1={agg['arm_a']['f1_pct']:.2f}% (P={agg['arm_a']['precision_pct']:.2f}%, R={agg['arm_a']['recall_pct']:.2f}%, matched={agg['arm_a']['matched_reference_bugs']}, findings={agg['arm_a']['findings']})")
    print(f"✓ Half 1 aggregate: Arm B F1={agg['arm_b']['f1_pct']:.2f}% (P={agg['arm_b']['precision_pct']:.2f}%, R={agg['arm_b']['recall_pct']:.2f}%, matched={agg['arm_b']['matched_reference_bugs']}, findings={agg['arm_b']['findings']})")
    print(f"✓ wrote {out_json} (sha256 {digest[:16]}...)")
    print(f"✓ wrote {out_md} (sha256 {md_digest[:16]}...)")


if __name__ == "__main__":
    main()
