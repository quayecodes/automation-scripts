"""System health report generator.

Usage:
  python 01-system/system_health_report.py --output reports/health.md --json reports/health.json
  python 01-system/system_health_report.py --threshold-cpu 80 --threshold-disk 85

Flags:
  --output           Markdown report destination.
  --json             Optional JSON export.
  --threshold-cpu    CPU warning threshold.
  --threshold-mem    Memory warning threshold.
  --threshold-disk   Disk warning threshold.

Examples:
  python 01-system/system_health_report.py --output health.md
  python 01-system/system_health_report.py --json health.json --output health.md
"""

from __future__ import annotations

import argparse
import json
import platform
from datetime import datetime
from pathlib import Path

import psutil
from automation_scripts.common import console, ensure_parent, human_bytes, human_duration, load_env, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a quick health snapshot for the current machine.")
    parser.add_argument("--output", type=Path, default=Path("system-health.md"), help="Markdown output file")
    parser.add_argument("--json", dest="json_output", type=Path, default=None, help="Optional JSON output file")
    parser.add_argument("--threshold-cpu", type=float, default=80.0)
    parser.add_argument("--threshold-mem", type=float, default=80.0)
    parser.add_argument("--threshold-disk", type=float, default=85.0)
    return parser


def build_report(args) -> dict:
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk_root = Path.cwd().anchor or "/"
    disk = psutil.disk_usage(disk_root)
    boot = datetime.fromtimestamp(psutil.boot_time())
    net = psutil.net_io_counters()
    data = {
        "timestamp": datetime.now().isoformat(),
        "platform": platform.platform(),
        "cpu_percent": cpu,
        "memory_percent": mem.percent,
        "memory_used": mem.used,
        "memory_total": mem.total,
        "disk_percent": disk.percent,
        "disk_used": disk.used,
        "disk_total": disk.total,
        "boot_time": boot.isoformat(),
        "uptime": human_duration((datetime.now() - boot).total_seconds()),
        "net_sent": net.bytes_sent,
        "net_recv": net.bytes_recv,
        "warnings": [],
    }
    if cpu >= args.threshold_cpu:
        data["warnings"].append(f"CPU usage above {args.threshold_cpu:.0f}%")
    if mem.percent >= args.threshold_mem:
        data["warnings"].append(f"Memory usage above {args.threshold_mem:.0f}%")
    if disk.percent >= args.threshold_disk:
        data["warnings"].append(f"Disk usage above {args.threshold_disk:.0f}%")
    return data


def render_markdown(report: dict) -> str:
    warnings = "\n".join(f"- {item}" for item in (report["warnings"] or ["No critical warnings detected."]))
    return f"""# System Health Report

- Timestamp: {report["timestamp"]}
- Platform: {report["platform"]}
- Uptime: {report["uptime"]}

## Utilization

- CPU: {report["cpu_percent"]:.1f}%
- Memory: {report["memory_percent"]:.1f}% ({human_bytes(report["memory_used"])} / {human_bytes(report["memory_total"])})
- Disk: {report["disk_percent"]:.1f}% ({human_bytes(report["disk_used"])} / {human_bytes(report["disk_total"])})

## Network

- Sent: {human_bytes(report["net_sent"])}
- Received: {human_bytes(report["net_recv"])}

## Warnings

{warnings}
"""


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    report = build_report(args)
    markdown = render_markdown(report)
    write_text(args.output, markdown)
    if args.json_output:
        ensure_parent(args.json_output)
        args.json_output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    console.print(f"[green]Health report written to[/green] {args.output}")
    if report["warnings"]:
        for warning in report["warnings"]:
            console.print(f"[yellow]Warning:[/yellow] {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
