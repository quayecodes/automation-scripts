"""Ping monitor.

Usage:
  python 07-network/ping_monitor.py --hosts 1.1.1.1 8.8.8.8 --count 5 --interval 1
  python 07-network/ping_monitor.py --hosts example.com --continuous

Flags:
  --hosts       One or more hosts to ping.
  --count       Number of pings per host.
  --interval    Delay between pings.
  --continuous  Keep pinging until stopped.

Examples:
  python 07-network/ping_monitor.py --hosts 1.1.1.1 8.8.8.8
  python 07-network/ping_monitor.py --hosts example.com --count 10 --interval 2
"""

from __future__ import annotations

import argparse
import platform
import subprocess
import time
from statistics import mean

from automation_scripts.common import console, load_env, make_table


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ping hosts and report latency.")
    parser.add_argument("--hosts", nargs="+", required=True)
    parser.add_argument("--count", type=int, default=4)
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--continuous", action="store_true")
    return parser


def ping_once(host: str) -> float | None:
    system = platform.system().lower()
    if system == "windows":
        cmd = ["ping", "-n", "1", host]
    else:
        cmd = ["ping", "-c", "1", "-W", "2", host]
    result = subprocess.run(cmd, text=True, capture_output=True, check=False)
    output = result.stdout + result.stderr
    for token in ("time=", "time<", "Average ="):
        if token in output:
            try:
                fragment = output.split(token, 1)[1]
                number = "".join(ch for ch in fragment if (ch.isdigit() or ch == "."))
                return float(number)
            except Exception:
                continue
    return None


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    samples: dict[str, list[float]] = {host: [] for host in args.hosts}

    iteration = 0
    while True:
        iteration += 1
        for host in args.hosts:
            latency = ping_once(host)
            if latency is not None:
                samples[host].append(latency)
        if not args.continuous and iteration >= args.count:
            break
        time.sleep(args.interval)

    table = make_table("Ping Summary", [("Host", "cyan"), ("Avg ms", "magenta"), ("Samples", "green")])
    for host, values in samples.items():
        table.add_row(host, f"{mean(values):.2f}" if values else "n/a", str(len(values)))
    console.print(table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

