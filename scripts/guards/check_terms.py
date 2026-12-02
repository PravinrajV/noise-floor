#!/usr/bin/env python3
"""Fail if any tracked file mentions a forbidden term.
The term list is not stored in the repo. It comes from the NF_FORBIDDEN_TERMS
environment variable (comma separated) or ~/.config/noise-floor/forbidden-terms.txt.
In CI a missing list is a failure, so the check can't silently pass."""
import os, re, subprocess, sys

ROOT = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()

def terms():
    env = os.environ.get("NF_FORBIDDEN_TERMS", "")
    if env.strip():
        return [t.strip() for t in env.split(",") if t.strip()]
    p = os.path.expanduser("~/.config/noise-floor/forbidden-terms.txt")
    if os.path.exists(p):
        return [l.strip() for l in open(p) if l.strip() and not l.startswith("#")]
    return []

def main():
    ts = terms()
    if not ts:
        if os.environ.get("CI"):
            print("forbidden-term list missing in CI"); sys.exit(1)
        print("warning: no forbidden-term list found locally, skipping"); return
    rx = re.compile("|".join(r"\b" + re.escape(t) + r"\b" for t in ts), re.I)
    files = [p for p in subprocess.check_output(["git", "-C", ROOT, "ls-files"], text=True).split("\n") if p]
    hits = 0
    for p in files:
        try:
            data = open(os.path.join(ROOT, p), encoding="utf-8", errors="ignore").read()
        except (IsADirectoryError, FileNotFoundError):
            continue
        for n, line in enumerate(data.split("\n"), 1):
            if rx.search(line):
                print(f"forbidden term in {p}:{n}"); hits += 1
        if rx.search(p):
            print(f"forbidden term in path {p}"); hits += 1
    log = subprocess.check_output(["git", "-C", ROOT, "log", "--format=%an %ae %s %b"], text=True) if subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True).returncode == 0 else ""
    if rx.search(log):
        print("forbidden term in commit history (author or message)"); hits += 1
    if hits:
        sys.exit(1)
    print("terms ok")

main()
