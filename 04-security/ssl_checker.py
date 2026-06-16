"""SSL certificate checker.

Usage:
  python 04-security/ssl_checker.py --host example.com --port 443
  python 04-security/ssl_checker.py --hosts example.com api.example.com --json ssl.json

Flags:
  --host        Single host to inspect.
  --hosts       Multiple hosts to inspect.
  --port       TLS port number.
  --json       Optional JSON output file.

Examples:
  python 04-security/ssl_checker.py --host github.com
  python 04-security/ssl_checker.py --hosts github.com quayecodes.com --port 443
"""

from __future__ import annotations

import argparse
import json
import socket
import ssl
from datetime import datetime, timezone
from pathlib import Path

from automation_scripts.common import console, load_env, make_table, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Check SSL certificate expiry and issuer details.")
    parser.add_argument("--host", default="")
    parser.add_argument("--hosts", nargs="*", default=[])
    parser.add_argument("--port", type=int, default=443)
    parser.add_argument("--json", dest="json_output", type=Path, default=None)
    return parser


def inspect(host: str, port: int) -> dict:
    context = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=5) as sock:
        with context.wrap_socket(sock, server_hostname=host) as wrapped:
            cert = wrapped.getpeercert()
    not_after = cert.get("notAfter", "")
    expires = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
    days_left = (expires - datetime.now(timezone.utc)).days
    return {
        "host": host,
        "issuer": dict(x[0] for x in cert.get("issuer", [])),
        "subject": dict(x[0] for x in cert.get("subject", [])),
        "expires": expires.isoformat(),
        "days_left": days_left,
        "serial_number": cert.get("serialNumber", ""),
    }


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    hosts = [args.host] if args.host else []
    hosts.extend(args.hosts)
    hosts = [host for host in hosts if host]
    if not hosts:
        console.print("[red]Provide --host or --hosts.[/red]")
        return 1

    results = []
    for host in hosts:
        try:
            results.append(inspect(host, args.port))
        except Exception as exc:
            results.append({"host": host, "error": str(exc)})

    table = make_table("SSL Summary", [("Host", "cyan"), ("Days Left", "magenta"), ("Issuer", "green"), ("Status", "yellow")])
    for row in results:
        if "error" in row:
            table.add_row(row["host"], "-", "-", f"error: {row['error']}")
        else:
            issuer = row["issuer"].get("commonName", "unknown")
            status = "expiring soon" if row["days_left"] < 14 else "ok"
            table.add_row(row["host"], str(row["days_left"]), issuer, status)
    console.print(table)
    if args.json_output:
        write_text(args.json_output, json.dumps(results, indent=2))
        console.print(f"[green]JSON written to[/green] {args.json_output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

