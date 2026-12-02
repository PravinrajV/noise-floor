#!/usr/bin/env python3
"""Fail if any tracked file is outside the path allowlist or looks like raw data."""
import fnmatch, os, subprocess, sys

ROOT = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
BANNED_EXT = (".zst", ".jsonl", ".parquet", ".pkl", ".csv", ".sqlite", ".duckdb", ".npy", ".npz", ".feather", ".arrow")
MAX_BYTES = 2 * 1024 * 1024

def patterns():
    with open(os.path.join(ROOT, "scripts/guards/allowed_paths.txt")) as f:
        return [l.strip() for l in f if l.strip() and not l.startswith("#")]

def tracked():
    staged = subprocess.check_output(["git", "-C", ROOT, "ls-files", "--cached"], text=True).split("\n")
    return [p for p in staged if p]

def main():
    pats, bad = patterns(), []
    for p in tracked():
        if not any(fnmatch.fnmatch(p, g) for g in pats):
            bad.append(f"not in allowlist: {p}")
        if p.lower().endswith(BANNED_EXT):
            bad.append(f"banned data extension: {p}")
        full = os.path.join(ROOT, p)
        if os.path.isfile(full) and os.path.getsize(full) > MAX_BYTES:
            bad.append(f"file over 2 MB: {p}")
    if bad:
        print("\n".join(bad)); sys.exit(1)
    print("paths ok")

main()
