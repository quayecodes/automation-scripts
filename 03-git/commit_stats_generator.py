"""Generate commit statistics for a repository.

Usage:
  python 03-git/commit_stats_generator.py --repo . --since 30d --output commit-stats.md
  python 03-git/commit_stats_generator.py --repo /path/to/repo --group-by author

Flags:
  --repo        Repository path.
  --since       Time window like 7d, 30d, or 1y.
  --group-by    Group by author or day.
  --output      Optional markdown report output.

Examples:
  python 03-git/commit_stats_generator.py --repo . --since 14d
  python 03-git/commit_stats_generator.py --repo . --group-by day --output stats.md
"""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from automation_scripts.common import console, load_env, make_table, parse_age, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Summarize recent commits.")
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--since", type=parse_age, default=parse_age("30d"))
    parser.add_argument("--group-by", choices=["author", "day"], default="author")
    parser.add_argument("--output", type=Path, default=None)
    return parser


def git_log(repo: Path, since: timedelta):
    since_str = (datetime.now() - since).strftime("%Y-%m-%d")
    result = subprocess.run(
        ["git", "-C", str(repo), "log", f"--since={since_str}", "--pretty=%an|%ad|%s", "--date=short"],
        text=True,
        capture_output=True,
        check=False,
    )
    rows = []
    for line in result.stdout.splitlines():
        if "|" not in line:
            continue
        author, day, subject = line.split("|", 2)
        rows.append((author, day, subject))
    return rows


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    rows = git_log(args.repo, args.since)
    if not rows:
        console.print("[yellow]No commits found for the selected range.[/yellow]")
        return 0

    counter = Counter()
    per_day = defaultdict(int)
    for author, day, _ in rows:
        counter[author] += 1
        per_day[day] += 1

    table = make_table("Commit Stats", [("Group", "cyan"), ("Commits", "magenta")])
    if args.group_by == "author":
        for name, count in counter.most_common():
            table.add_row(name, str(count))
    else:
        for day in sorted(per_day):
            table.add_row(day, str(per_day[day]))
    console.print(table)

    if args.output:
        if args.group_by == "author":
            body = "\n".join(f"- {name}: {count}" for name, count in counter.most_common())
        else:
            body = "\n".join(f"- {day}: {per_day[day]}" for day in sorted(per_day))
        write_text(args.output, f"# Commit Stats\n\n{body}\n")
        console.print(f"[green]Report written to[/green] {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

