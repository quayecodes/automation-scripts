"""Failed login monitor.

Usage:
  python 04-security/failed_login_monitor.py --log-file /var/log/auth.log --since 24h
  python 04-security/failed_login_monitor.py --log-file security.log --top 20

Flags:
  --log-file   Path to an authentication log file.
  --since      Optional age filter such as 24h or 7d.
  --top       Number of offenders to display.

Examples:
  python 04-security/failed_login_monitor.py --log-file /var/log/auth.log
  python 04-security/failed_login_monitor.py --log-file security.log --since 7d --top 10
"""

from __future__ import annotations

import argparse
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from automation_scripts.common import console, load_env, make_table, parse_age


FAILED_PATTERNS = [
    re.compile(r"Failed password.*from (?P<ip>[0-9a-fA-F:.]+)"),
    re.compile(r"authentication failure.*rhost=(?P<ip>[0-9a-fA-F:.]+)"),
    re.compile(r"Invalid user .* from (?P<ip>[0-9a-fA-F:.]+)"),
]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Summarize failed login attempts from an auth log.")
    parser.add_argument("--log-file", type=Path, required=True)
    parser.add_argument("--since", type=parse_age, default=None)
    parser.add_argument("--top", type=int, default=10)
    return parser


def parse_syslog_timestamp(line: str) -> datetime | None:
    if len(line) < 15:
        return None
    try:
        return datetime.strptime(f"{datetime.now().year} {line[:15]}", "%Y %b %d %H:%M:%S")
    except ValueError:
        return None


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    if not args.log_file.exists():
        console.print(f"[red]Log file not found:[/red] {args.log_file}")
        return 1

    counter = Counter()
    cutoff = datetime.now() - args.since if args.since else None
    for line in args.log_file.read_text(errors="ignore", encoding="utf-8").splitlines():
        if cutoff:
            timestamp = parse_syslog_timestamp(line)
            if timestamp and timestamp < cutoff:
                continue
        for pattern in FAILED_PATTERNS:
            match = pattern.search(line)
            if match:
                counter[match.group("ip")] += 1
                break

    table = make_table("Failed Logins", [("Source IP", "cyan"), ("Attempts", "magenta")])
    for ip, count in counter.most_common(args.top):
        table.add_row(ip, str(count))
    console.print(table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
