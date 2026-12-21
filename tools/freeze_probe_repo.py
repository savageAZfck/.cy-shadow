#!/usr/bin/env python3
"""Freeze a PROBE target repository at T0 and extract locked ground truth.

Steps (fail closed):
  1. Clone into an isolated staging folder (partial clone, blobless).
  2. Resolve the exact final commit at or before 2024-12-31T23:59:59Z (T0).
  3. Extract maintainer commits in [2025-01-01, 2026-07-01] into ground_truth/<repo>/.
  4. Materialize the clean T0 tree into frozen/<repo>/ (archive, no .git).
  5. Write a SHA-256 manifest of every frozen file into manifests/<repo>.sha256.json.
  6. Delete the staging clone.

Only reads the repository at/through T0 for the snapshot. Ground truth is stored
separately and is never referenced by Arm A or Arm B processes.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STAGING_BASE = "/tmp/cy_shadow_sweep_staging"
T0_CUTOFF = "2024-12-31T23:59:59Z"
WIN_START = "2025-01-01T00:00:00Z"
WIN_END = "2026-07-01T23:59:59Z"

SOURCE_EXTS = (".py", ".pyi", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
TEST_DIR_NAMES = {"test", "tests", "__tests__", "spec", "specs", "testing",
                  "testdata", "fixtures", "__fixtures__", "e2e", "integration"}
DOC_DIR_NAMES = {"docs", "doc", "documentation", "site", "website", "examples",
                 "example", "benchmarks", "benchmark", "scripts", "ci", ".github"}
SKIP_SUBJECT = re.compile(
    r"^(docs?|ci|chore|build|deps?|bump|release|typing|types|style|lint|format|"
    r"test|tests|merge|revert|wip)\b", re.I)
FIX_SUBJECT = re.compile(
    r"\b(fix|fixes|fixed|bug|bugfix|correct|corrects|crash|crashes|error|errors|"
    r"fail|fails|failed|regression|regress|wrong|broken|prevent|avoid|handle|"
    r"handles|missing|edge|panic|exception|overflow|underflow|nan|invalid|typo|"
    r"issue|race|leak|hang|infinite|deadlock|off[- ]by[- ]one|out[- ]of[- ]bounds|"
    r"incorrect|unexpected|mismatch)\b", re.I)


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, text=True, **kw)


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_test_path(path):
    parts = path.replace("\\", "/").split("/")
    if any(p.lower() in TEST_DIR_NAMES for p in parts[:-1]):
        return True
    base = parts[-1].lower()
    if base.startswith("test_") or base.endswith("_test.py"):
        return True
    if ".test." in base or ".spec." in base:
        return True
    return False


def is_doc_path(path):
    parts = path.replace("\\", "/").split("/")
    return any(p.lower() in DOC_DIR_NAMES for p in parts[:-1])


def is_source_path(path):
    low = path.lower()
    if not low.endswith(SOURCE_EXTS):
        return False
    if is_test_path(path) or is_doc_path(path):
        return False
    return True


def classify_fix(subject, files):
    if not subject or SKIP_SUBJECT.search(subject.strip()):
        return False
    if not FIX_SUBJECT.search(subject):
        return False
    return any(is_source_path(f) for f in files)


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
                entries.append({"path": rel, "type": "symlink",
                                "target": os.readlink(full)})
            else:
                entries.append({"path": rel, "type": "file",
                                 "size": os.path.getsize(full),
                                 "sha256": sha256_file(full)})
    overall = hashlib.sha256()
    for e in entries:
        overall.update(json.dumps(e, sort_keys=True).encode() + b"\n")
    return entries, overall.hexdigest()


def parse_commits(text):
    """Parse git log with @@C@@ record headers and --name-only file lines."""
    commits = []
    cur = None
    for line in text.splitlines():
        if line.startswith("@@C@@"):
            if cur is not None:
                commits.append(cur)
            rest = line[len("@@C@@"):]
            parts = rest.split("\x1f")
            sha = parts[0] if len(parts) > 0 else ""
            adate = parts[1] if len(parts) > 1 else ""
            cdate = parts[2] if len(parts) > 2 else ""
            subject = parts[3] if len(parts) > 3 else ""
            body = parts[4] if len(parts) > 4 else ""
            cur = {"commit": sha, "author_date": adate, "commit_date": cdate,
                   "subject": subject.strip(), "body": body.strip()[:2000],
                   "files": []}
        elif line.strip() and cur is not None:
            cur["files"].append(line.strip())
    if cur is not None:
        commits.append(cur)
    return commits


def freeze(repo, url, language, ref_bugs):
    frozen_dir = os.path.join(ROOT, "frozen", repo)
    manifest_dir = os.path.join(ROOT, "manifests")
    gt_dir = os.path.join(ROOT, "ground_truth", repo)
    meta_path = os.path.join(manifest_dir, f"{repo}.meta.json")

    if os.path.exists(meta_path) and os.path.exists(frozen_dir):
        # Idempotent: verify existing manifest against frozen tree.
        meta = json.load(open(meta_path))
        if meta.get("manifest_sha256"):
            entries, overall = sha256_tree(frozen_dir)
            ok = overall == meta["manifest_sha256"]
            print(f"[freeze] {repo}: already frozen T0={meta['t0_commit'][:12]} manifest_ok={ok}")
            if not ok:
                print(f"✗ {repo}: frozen tree does not match sealed manifest", file=sys.stderr)
                return 1
            return 0

    os.makedirs(STAGING_BASE, exist_ok=True)
    os.makedirs(manifest_dir, exist_ok=True)
    staging = tempfile.mkdtemp(prefix=f"{repo}-", dir=STAGING_BASE)
    try:
        print(f"[freeze] {repo}: cloning {url} (blobless partial clone) ...")
        run(["git", "clone", "--filter=blob:none", "--no-checkout", "--quiet", url, staging])
        branch = run(["git", "-C", staging, "symbolic-ref", "--short", "HEAD"],
                     capture_output=True).stdout.strip()
        t0 = run(["git", "-C", staging, "rev-list", "-1", f"--before={T0_CUTOFF}",
                  "HEAD"], capture_output=True).stdout.strip()
        if not t0:
            raise RuntimeError("no commit at or before T0 cutoff")
        t0_meta = run(["git", "-C", staging, "show", "-s", "--format=%cI%n%aI%n%s",
                       t0], capture_output=True).stdout.strip().splitlines()
        out = run(["git", "-C", staging, "log", f"--since={WIN_START}",
                   f"--until={WIN_END}", "--no-merges",
                   "--pretty=format:@@C@@%H%x1f%aI%x1f%cI%x1f%s%x1f%b%x1f",
                   "--name-only", "HEAD"], capture_output=True).stdout
        commits = parse_commits(out)
        fixes = []
        for c in commits:
            if classify_fix(c["subject"], c["files"]):
                fixes.append({
                    "commit": c["commit"],
                    "date": (c["author_date"] or c["commit_date"])[:10],
                    "subject": c["subject"],
                    "files": sorted(set(c["files"])),
                    "source_files": sorted({f for f in c["files"] if is_source_path(f)}),
                })
        fixes.sort(key=lambda x: (x["date"], x["commit"]))

        # Materialize T0 clean tree (git archive excludes .git).
        if os.path.exists(frozen_dir):
            shutil.rmtree(frozen_dir)
        os.makedirs(frozen_dir)
        env = dict(os.environ)
        p1 = subprocess.Popen(["git", "-C", staging, "archive", t0],
                              stdout=subprocess.PIPE, env=env)
        p2 = subprocess.Popen(["tar", "-x", "-C", frozen_dir], stdin=p1.stdout)
        p1.stdout.close()
        rc2 = p2.wait()
        rc1 = p1.wait()
        if rc1 != 0 or rc2 != 0:
            raise RuntimeError(f"git archive/tar failed rc={rc1},{rc2}")
        # Ensure no git metadata escaped.
        for dirpath, dirnames, _ in os.walk(frozen_dir):
            for d in list(dirnames):
                if d == ".git":
                    shutil.rmtree(os.path.join(dirpath, d), ignore_errors=True)
        if os.path.exists(os.path.join(frozen_dir, ".git")):
            raise RuntimeError(".git present in frozen snapshot after strip")

        entries, overall = sha256_tree(frozen_dir)
        manifest = {
            "repo": repo,
            "url": url,
            "language": language,
            "t0_commit": t0,
            "t0_commit_date": t0_meta[0] if t0_meta else "",
            "t0_author_date": t0_meta[1] if len(t0_meta) > 1 else "",
            "t0_subject": t0_meta[2] if len(t0_meta) > 2 else "",
            "default_branch": branch,
            "cutoff_utc": T0_CUTOFF,
            "git_history_present": False,
            "file_count": len(entries),
            "total_bytes": sum(e.get("size", 0) for e in entries if e["type"] == "file"),
            "manifest_sha256": overall,
            "created_utc": utc_now(),
        }
        manifest_path = os.path.join(manifest_dir, f"{repo}.sha256.json")
        with open(manifest_path, "w") as f:
            json.dump({"manifest": manifest, "files": entries}, f, indent=1)
        with open(meta_path, "w") as f:
            json.dump(manifest, f, indent=2)

        # Locked ground truth (separate folder, never on the audit path).
        if os.path.exists(gt_dir):
            shutil.rmtree(gt_dir)
        os.makedirs(gt_dir)
        gt = {
            "repo": repo,
            "url": url,
            "language": language,
            "t0_commit": t0,
            "window": {"start": WIN_START, "end": WIN_END, "inclusive": True},
            "reference_bugs_probe": ref_bugs,
            "criteria": ("Maintainer commits in window whose subject matches a bug-fix "
                         "pattern and that touch at least one non-test source file. "
                         "Excludes docs/CI/chore/build/deps/test-only/merge commits."),
            "window_commits_total": len(commits),
            "fix_commits_total": len(fixes),
            "fixes": fixes,
            "created_utc": utc_now(),
        }
        gt_path = os.path.join(gt_dir, "reference_fixes.json")
        with open(gt_path, "w") as f:
            json.dump(gt, f, indent=1)
        gt_sha = sha256_file(gt_path)
        with open(os.path.join(gt_dir, "GROUND_TRUTH_LOCK.json"), "w") as f:
            json.dump({"repo": repo, "t0_commit": t0,
                       "reference_fixes_sha256": gt_sha,
                       "fix_commits_total": len(fixes),
                       "locked_utc": utc_now()}, f, indent=2)
        for name in os.listdir(gt_dir):
            os.chmod(os.path.join(gt_dir, name), 0o444)
        os.chmod(gt_dir, 0o555)

        print(f"[freeze] {repo}: T0={t0[:12]} date={manifest['t0_commit_date']} "
              f"files={len(entries)} bytes={manifest['total_bytes']} "
              f"window_commits={len(commits)} fix_commits={len(fixes)} "
              f"manifest={overall[:16]}")
        return 0
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("url")
    ap.add_argument("--language", default="python")
    ap.add_argument("--ref-bugs", type=int, default=0)
    args = ap.parse_args()
    sys.exit(freeze(args.repo, args.url, args.language, args.ref_bugs))


if __name__ == "__main__":
    main()
