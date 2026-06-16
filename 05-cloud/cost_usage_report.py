"""Generate a cloud cost usage report from billing CSV exports.

Usage:
  python 05-cloud/cost_usage_report.py --csv billing.csv --group-by service --output cost-report.md
  python 05-cloud/cost_usage_report.py --csv export.csv --group-by project

Flags:
  --csv        Billing export CSV file.
  --group-by   Column name hint: service, project, account, or region.
  --output     Optional markdown output file.

Examples:
  python 05-cloud/cost_usage_report.py --csv aws-costs.csv --group-by service
  python 05-cloud/cost_usage_report.py --csv gcp-billing.csv --group-by project --output report.md
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

from automation_scripts.common import console, load_env, make_table, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Summarize a cloud billing export CSV.")
    parser.add_argument("--csv", dest="csv_file", type=Path, required=True)
    parser.add_argument("--group-by", choices=["service", "project", "account", "region"], default="service")
    parser.add_argument("--output", type=Path, default=None)
    return parser


def pick_field(headers: list[str], group_by: str) -> str | None:
    candidates = {
        "service": ["service", "service description", "product", "sku"],
        "project": ["project", "project id", "project name"],
        "account": ["account", "billing account", "subscription", "payer"],
        "region": ["region", "location"],
    }[group_by]
    lowered = {header.lower(): header for header in headers}
    for candidate in candidates:
        for header_lower, original in lowered.items():
            if candidate in header_lower:
                return original
    return None


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    if not args.csv_file.exists():
        console.print(f"[red]CSV file not found:[/red] {args.csv_file}")
        return 1

    with args.csv_file.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)

    if not rows:
        console.print("[yellow]No rows found in CSV.[/yellow]")
        return 0

    group_field = pick_field(list(rows[0].keys()), args.group_by)
    cost_field = next((h for h in rows[0].keys() if "cost" in h.lower() or "amount" in h.lower() or "charge" in h.lower()), None)
    if not group_field or not cost_field:
        console.print("[red]Could not identify the grouping or cost columns automatically.[/red]")
        return 1

    totals = Counter()
    for row in rows:
        key = row.get(group_field, "unknown") or "unknown"
        try:
            value = float(row.get(cost_field, "0") or 0)
        except ValueError:
            value = 0.0
        totals[key] += value

    table = make_table("Cost Usage", [("Group", "cyan"), ("Cost", "magenta")])
    for key, value in totals.most_common():
        table.add_row(key, f"{value:.2f}")
    console.print(table)

    if args.output:
        body = "\n".join(f"- {key}: {value:.2f}" for key, value in totals.most_common())
        write_text(args.output, f"# Cost Usage Report\n\n{body}\n")
        console.print(f"[green]Report written to[/green] {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

