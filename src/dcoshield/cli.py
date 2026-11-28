"""Command-line interface for dcoshield."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from .checker import Commit, parse_commits, unsigned

LOG_FORMAT = f"%H{chr(31)}%an{chr(31)}%ae{chr(31)}%B{chr(31)}%G?{chr(30)}"


def load_commits(repo: Path, rev: str) -> list[Commit]:
    """Read commits from a local git repository."""
    result = subprocess.run(
        ["git", "-C", str(repo), "log", "--format=" + LOG_FORMAT, rev],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git log failed")
    return parse_commits(result.stdout)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dcoshield",
        description="Verify that commits carry a DCO sign-off matching their author.",
    )
    parser.add_argument("rev", nargs="?", default="HEAD~5..HEAD", help="git revision range")
    parser.add_argument("--repo", type=Path, default=Path("."), help="local repository path")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = parser.parse_args(argv)

    try:
        commits = load_commits(args.repo, args.rev)
    except RuntimeError as exc:
        print(f"dcoshield: {exc}")
        return 2

    missing = unsigned(commits)
    if args.json:
        print(
            json.dumps(
                [
                    {
                        "sha": c.sha,
                        "author": f"{c.author_name} <{c.author_email}>",
                        "signature": c.signature_status,
                        "dco_ok": c.dco_ok,
                    }
                    for c in commits
                ],
                indent=2,
            )
        )
    else:
        for commit in commits:
            mark = "OK" if commit.dco_ok else "MISSING"
            print(f"{mark:<8} {commit.sha[:12]}  {commit.author_name} <{commit.author_email}>")
        print(f"\n{len(missing)} of {len(commits)} commit(s) need a sign-off.")
        if missing:
            print("Fix the last commit with: git commit --amend --signoff --no-edit")
            print(
                "Fix a range with: git rebase --exec 'git commit --amend --signoff' BASE"
            )
    return 1 if missing else 0
