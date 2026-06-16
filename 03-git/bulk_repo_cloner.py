"""Bulk repository cloner.

Usage:
  python 03-git/bulk_repo_cloner.py --input repos.txt --dest cloned --depth 1
  python 03-git/bulk_repo_cloner.py --repos https://github.com/org/repo.git owner/other-repo

Flags:
  --input     File containing one repo URL or owner/repo per line.
  --repos     Repositories passed directly on the command line.
  --dest      Destination directory.
  --depth     Optional clone depth.

Examples:
  python 03-git/bulk_repo_cloner.py --input repos.txt --dest work
  python 03-git/bulk_repo_cloner.py --repos https://github.com/quayecodes/automation-scripts.git
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from automation_scripts.common import console, load_env, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Clone many repositories with progress-friendly output.")
    parser.add_argument("--input", type=Path, help="File with one repo per line")
    parser.add_argument("--repos", nargs="*", default=[], help="Repos or URLs passed directly")
    parser.add_argument("--dest", type=Path, default=Path("cloned-repos"))
    parser.add_argument("--depth", type=int, default=0)
    return parser


def normalize_repo(entry: str) -> str:
    item = entry.strip()
    if not item:
        return ""
    if item.startswith("http://") or item.startswith("https://") or item.endswith(".git"):
        return item
    if "/" in item:
        return f"https://github.com/{item}.git"
    return item


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    repos = list(args.repos)
    if args.input and args.input.exists():
        repos.extend(line.strip() for line in args.input.read_text(encoding="utf-8").splitlines())
    normalized = []
    for repo in repos:
        value = normalize_repo(repo)
        if value:
            normalized.append(value)
    repos = normalized
    if not repos:
        console.print("[red]No repositories supplied.[/red]")
        return 1

    args.dest.mkdir(parents=True, exist_ok=True)
    manifest = []
    for repo in repos:
        target_name = repo.rsplit("/", 1)[-1].removesuffix(".git")
        target = args.dest / target_name
        command = ["git", "clone"]
        if args.depth > 0:
            command += ["--depth", str(args.depth)]
        command += [repo, str(target)]
        console.print(f"[cyan]Cloning[/cyan] {repo} -> {target}")
        result = subprocess.run(command, text=True, capture_output=True)
        manifest.append(f"{repo} -> {target} ({'ok' if result.returncode == 0 else 'failed'})")
        if result.returncode != 0:
            console.print(result.stderr or result.stdout)

    write_text(args.dest / "clone-manifest.txt", "\n".join(manifest) + "\n")
    console.print(f"[green]Manifest written to[/green] {args.dest / 'clone-manifest.txt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
