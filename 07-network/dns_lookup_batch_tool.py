"""Batch DNS lookup tool.

Usage:
  python 07-network/dns_lookup_batch_tool.py --input domains.txt --records A MX TXT --output dns-report.md
  python 07-network/dns_lookup_batch_tool.py --domains example.com github.com --records A AAAA

Flags:
  --input       File containing one domain per line.
  --domains     Domains passed directly on the CLI.
  --records     DNS record types to query.
  --output      Optional markdown output file.

Examples:
  python 07-network/dns_lookup_batch_tool.py --domains example.com github.com --records A MX
  python 07-network/dns_lookup_batch_tool.py --input domains.txt --records A AAAA TXT
"""

from __future__ import annotations

import argparse
from pathlib import Path

import dns.resolver
from automation_scripts.common import console, load_env, make_table, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Look up DNS records for many domains.")
    parser.add_argument("--input", type=Path, default=None)
    parser.add_argument("--domains", nargs="*", default=[])
    parser.add_argument("--records", nargs="+", default=["A", "AAAA", "MX"])
    parser.add_argument("--output", type=Path, default=None)
    return parser


def load_domains(args) -> list[str]:
    domains = list(args.domains)
    if args.input and args.input.exists():
        domains.extend(line.strip() for line in args.input.read_text(encoding="utf-8").splitlines() if line.strip())
    return sorted(set(domains))


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    domains = load_domains(args)
    if not domains:
        console.print("[red]Provide --domains or --input.[/red]")
        return 1

    table = make_table("DNS Lookup Results", [("Domain", "cyan"), ("Record", "magenta"), ("Answer", "green")])
    output_lines = ["# DNS Lookup Report", ""]
    for domain in domains:
        output_lines.append(f"## {domain}")
        for record in args.records:
            try:
                answers = [str(answer).strip() for answer in dns.resolver.resolve(domain, record)]
            except Exception as exc:
                answers = [f"error: {exc}"]
            for answer in answers:
                table.add_row(domain, record, answer)
            output_lines.append(f"- {record}: {', '.join(answers)}")
        output_lines.append("")
    console.print(table)

    if args.output:
        write_text(args.output, "\n".join(output_lines).strip() + "\n")
        console.print(f"[green]Report written to[/green] {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

