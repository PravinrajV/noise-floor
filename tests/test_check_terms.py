#!/usr/bin/env python3
"""Prove the term guard ignores merge-commit authors and still fails on a real commit.

The fixture term is built at runtime so this file itself stays clean under the guard.
"""
import os, subprocess, sys, tempfile, textwrap, unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parents[1] / "scripts" / "guards" / "check_terms.py"
# A made-up stand-in, assembled so this test file does not contain a live term.
TERM = "Acme" + "Corp"


def run(cwd, env, *args):
    e = os.environ.copy()
    e.pop("GITHUB_EVENT_NAME", None)
    e.pop("GITHUB_BASE_REF", None)
    e.pop("NF_COMMIT_RANGE", None)
    e.pop("CI", None)
    e.update(env)
    e["NF_FORBIDDEN_TERMS"] = TERM
    return subprocess.run(args, cwd=cwd, env=e, text=True, capture_output=True)


def git(cwd, *args):
    subprocess.check_call(["git", "-C", cwd, *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def init_repo():
    tmp = tempfile.mkdtemp(prefix="nf-terms-")
    git(tmp, "init", "-q", "-b", "main")
    git(tmp, "config", "user.name", "Pat Example")
    git(tmp, "config", "user.email", "pat@example.com")
    Path(tmp, "README.md").write_text("ok\n")
    git(tmp, "add", "README.md")
    git(tmp, "commit", "-qm", "initial")
    return tmp


class CheckTerms(unittest.TestCase):
    def test_merge_commit_author_is_ignored(self):
        repo = init_repo()
        git(repo, "checkout", "-qb", "feature")
        Path(repo, "feature.txt").write_text("ok\n")
        git(repo, "add", "feature.txt")
        git(repo, "commit", "-qm", "add feature")
        git(repo, "checkout", "-q", "main")
        # Merge as a GitHub pull_request checkout would: a merge commit whose
        # author is a name that would otherwise trip the guard.
        env = {
            "GIT_AUTHOR_NAME": TERM + " Labs",
            "GIT_AUTHOR_EMAIL": "owner@users.noreply.github.com",
            "GIT_COMMITTER_NAME": "GitHub",
            "GIT_COMMITTER_EMAIL": "noreply@github.com",
        }
        r = run(repo, env, "git", "merge", "--no-ff", "-m", "Merge feature into main", "feature")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run(repo, {}, sys.executable, str(GUARD))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("terms ok", r.stdout)

    def test_real_commit_message_fails(self):
        repo = init_repo()
        Path(repo, "note.txt").write_text("ok\n")
        git(repo, "add", "note.txt")
        git(repo, "commit", "-qm", f"mention {TERM} in the message")
        r = run(repo, {}, sys.executable, str(GUARD))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("commit history", r.stdout)

    def test_real_commit_author_fails(self):
        repo = init_repo()
        Path(repo, "note.txt").write_text("ok\n")
        git(repo, "add", "note.txt")
        env = {"GIT_AUTHOR_NAME": "Team " + TERM, "GIT_AUTHOR_EMAIL": "a@example.com"}
        r = run(repo, env, "git", "commit", "-qm", "clean message")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run(repo, {}, sys.executable, str(GUARD))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("commit history", r.stdout)

    def test_coauthor_trailer_fails(self):
        repo = init_repo()
        Path(repo, "note.txt").write_text("ok\n")
        git(repo, "add", "note.txt")
        msg = textwrap.dedent(f"""\
            add a file

            Co-authored-by: {TERM} Bot <bot@example.com>
        """)
        subprocess.check_call(["git", "-C", repo, "commit", "-qm", msg], stdout=subprocess.DEVNULL)
        r = run(repo, {}, sys.executable, str(GUARD))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("commit history", r.stdout)

    def test_tracked_file_fails(self):
        repo = init_repo()
        Path(repo, "note.txt").write_text(f"written by {TERM}\n")
        git(repo, "add", "note.txt")
        git(repo, "commit", "-qm", "add a note")
        r = run(repo, {}, sys.executable, str(GUARD))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("forbidden term in note.txt:1", r.stdout)


if __name__ == "__main__":
    unittest.main()
