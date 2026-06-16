"""Track network bandwidth usage over time.

Usage:
  python 07-network/bandwidth_tracker.py --interval 2 --iterations 10
  python 07-network/bandwidth_tracker.py --interval 1 --output bandwidth.md

Flags:
  --interval     Seconds between samples.
  --iterations   Number of samples.
  --output       Optional markdown output file.

Examples:
  python 07-network/bandwidth_tracker.py --interval 2 --iterations 5
  python 07-network/bandwidth_tracker.py --interval 1 --iterations 10 --output bandwidth.md
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import psutil
from automation_scripts.common import console, human_bytes, load_env, make_table, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Measure network throughput from interface counters.")
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--iterations", type=int, default=5)
    parser.add_argument("--output", type=Path, default=None)
    return parser


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    previous = psutil.net_io_counters()
    samples = []
    for _ in range(args.iterations):
        time.sleep(args.interval)
        current = psutil.net_io_counters()
        delta_sent = current.bytes_sent - previous.bytes_sent
        delta_recv = current.bytes_recv - previous.bytes_recv
        samples.append((delta_sent, delta_recv))
        previous = current

    table = make_table("Bandwidth Tracker", [("Sample", "cyan"), ("Sent", "magenta"), ("Received", "green")])
    for index, (sent, recv) in enumerate(samples, start=1):
        table.add_row(str(index), human_bytes(sent), human_bytes(recv))
    console.print(table)

    if args.output:
        body = "\n".join(f"- sample {idx}: sent {human_bytes(sent)}, received {human_bytes(recv)}" for idx, (sent, recv) in enumerate(samples, start=1))
        write_text(args.output, f"# Bandwidth Tracker\n\n{body}\n")
        console.print(f"[green]Report written to[/green] {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

