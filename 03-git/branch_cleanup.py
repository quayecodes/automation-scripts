"""Local branch cleanup utility.

Usage:
  python 03-git/branch_cleanup.py --base main --delete-merged
  python 03-git/branch_cleanup.py --base develop --dry-run --protect-branches main develop

Flags:
  --base              Base branch used when checking merge status.
  --delete-merged     Delete branches merged into the base branch.
  --dry-run           Print candidates without deleting.
  --protect-branches  Branches that should never be removed.

Examples:
  python 03-git/branch_cleanup.py --base main --delete-merged
  python 03-git/branch_cleanup.py --base main --protect-branches main release/*
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from automation_scripts.common import console, is_git_repo, load_env, make_table


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Remove merged local branches safely.")
    parser.add_argument("--base", default="main")
    parser.add_argument("--delete-merged", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--protect-branches", nargs="*", default=["main", "master", "develop"])
    return parser


def branches() -> list[str]:
    result = subprocess.run(["git", "branch", "--format", "%(refname:short)"], text=True, capture_output=True, check=False)
    return [line.strip().lstrip("* ").strip() for line in result.stdout.splitlines() if line.strip()]


def merged_into(base: str) -> list[str]:
    result = subprocess.run(["git", "branch", "--merged", base, "--format", "%(refname:short)"], text=True, capture_output=True, check=False)
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    if not is_git_repo(Path(".")):
        console.print("[red]This command must be run inside a Git repository.[/red]")
        return 1

    protected = set(args.protect_branches)
    all_branches = branches()
    merged = set(merged_into(args.base)) if args.delete_merged else set()

    table = make_table("Branch Cleanup", [("Branch", "cyan"), ("Action", "magenta")])
    for branch in all_branches:
        if branch in protected:
            table.add_row(branch, "protected")
            continue
        if args.delete_merged and branch in merged and branch != args.base:
            action = "would delete" if args.dry_run else "deleted"
            table.add_row(branch, action)
            if not args.dry_run:
                subprocess.run(["git", "branch", "-d", branch], check=False)
        else:
            table.add_row(branch, "keep")
    console.print(table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

