"""Process monitor.

Usage:
  python 01-system/process_monitor.py --top 10 --interval 2 --iterations 5
  python 01-system/process_monitor.py --sort memory --watch python

Flags:
  --top          Number of processes to display.
  --interval     Refresh interval in seconds.
  --iterations   Number of refresh cycles to run.
  --sort        Sort by cpu or memory.
  --watch       Highlight processes matching this substring.

Examples:
  python 01-system/process_monitor.py --top 15 --interval 1
  python 01-system/process_monitor.py --watch docker --iterations 10
"""

from __future__ import annotations

import argparse
import time

import psutil
from automation_scripts.common import console, human_bytes, load_env, make_table


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Watch top running processes in real time.")
    parser.add_argument("--top", type=int, default=10, help="Number of rows to show")
    parser.add_argument("--interval", type=float, default=2.0, help="Seconds between refreshes")
    parser.add_argument("--iterations", type=int, default=1, help="Number of refreshes")
    parser.add_argument("--sort", choices=["cpu", "memory"], default="cpu", help="Sort column")
    parser.add_argument("--watch", default="", help="Substring to highlight")
    return parser


def snapshot(sort_key: str):
    rows = []
    for proc in psutil.process_iter(["pid", "name", "username", "cpu_percent", "memory_info", "status"]):
        try:
            info = proc.info
            rows.append(
                {
                    "pid": info["pid"],
                    "name": info["name"] or "",
                    "user": info.get("username") or "",
                    "cpu": info.get("cpu_percent") or 0.0,
                    "memory": (info.get("memory_info").rss if info.get("memory_info") else 0),
                    "status": info.get("status") or "",
                }
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    key = "cpu" if sort_key == "cpu" else "memory"
    return sorted(rows, key=lambda item: item[key], reverse=True)


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    for cycle in range(args.iterations):
        table = make_table(
            f"Process Monitor Cycle {cycle + 1}",
            [("PID", "cyan"), ("Name", "white"), ("CPU %", "yellow"), ("Memory", "magenta"), ("User", "green"), ("Status", "blue")],
        )
        for proc in snapshot(args.sort)[: args.top]:
            name = proc["name"]
            if args.watch and args.watch.lower() in name.lower():
                name = f"[bold red]{name}[/bold red]"
            table.add_row(
                str(proc["pid"]),
                name,
                f"{proc['cpu']:.1f}",
                human_bytes(proc["memory"]),
                proc["user"],
                proc["status"],
            )
        console.print(table)
        if cycle < args.iterations - 1:
            time.sleep(args.interval)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

