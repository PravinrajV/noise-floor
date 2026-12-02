#!/usr/bin/env python3
"""Fail if any tracked file or real commit mentions a forbidden term.

The term list is not stored in the repo. It comes from the NF_FORBIDDEN_TERMS
environment variable (comma separated) or ~/.config/noise-floor/forbidden-terms.txt.
In CI a missing list is a failure, so the check can't silently pass.

Commit history is scanned with --no-merges over a commit range:
- NF_COMMIT_RANGE, if set (for example origin/main..HEAD)
- otherwise the whole reachable history

Merge commits are skipped. GitHub authors a pull_request merge checkout (and
GitHub UI merges) with the account display name, which may be a name this
repo must not contain. A forbidden term in any non-merge commit still fails.
"""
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


def git(*args, check=True):
    return subprocess.run(["git", "-C", ROOT, *args], check=check, capture_output=True, text=True)


def commit_range():
    specified = os.environ.get("NF_COMMIT_RANGE", "").strip()
    if specified:
        return specified
    # pull_request: scan only the branch's own commits, not main's history
    # and not GitHub's generated merge commit (the merge checkout is HEAD).
    base = os.environ.get("GITHUB_BASE_REF", "").strip()
    if os.environ.get("GITHUB_EVENT_NAME") == "pull_request" and base:
        return f"origin/{base}..HEAD"
    return "HEAD"


def main():
    ts = terms()
    if not ts:
        if os.environ.get("CI"):
            print("forbidden-term list missing in CI")
            sys.exit(1)
        print("warning: no forbidden-term list found locally, skipping")
        return
    rx = re.compile("|".join(r"\b" + re.escape(t) + r"\b" for t in ts), re.I)
    files = [p for p in git("ls-files").stdout.split("\n") if p]
    hits = 0
    for p in files:
        try:
            data = open(os.path.join(ROOT, p), encoding="utf-8", errors="ignore").read()
        except (IsADirectoryError, FileNotFoundError):
            continue
        for n, line in enumerate(data.split("\n"), 1):
            if rx.search(line):
                print(f"forbidden term in {p}:{n}")
                hits += 1
        if rx.search(p):
            print(f"forbidden term in path {p}")
            hits += 1

    if git("rev-parse", "HEAD", check=False).returncode == 0:
        rng = commit_range()
        # First parent of a merge (the base) is excluded by A..B. --no-merges
        # drops GitHub's generated merge commit when the checkout is that merge.
        log = git("log", "--no-merges", f"--format=%H%n%an%n%ae%n%cn%n%ce%n%B", rng).stdout
        if rx.search(log):
            print("forbidden term in commit history (author, committer or message)")
            hits += 1

    if hits:
        sys.exit(1)
    print("terms ok")


main()
