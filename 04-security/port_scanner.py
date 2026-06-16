"""TCP port scanner.

Usage:
  python 04-security/port_scanner.py --host 127.0.0.1 --ports 1-1024
  python 04-security/port_scanner.py --host example.com --ports 22,80,443 --timeout 0.5

Flags:
  --host        Host or IP to scan.
  --ports       Port list or ranges like 22,80,443 or 1-1024.
  --timeout     Socket timeout in seconds.
  --workers     Number of threads.
  --top-services  Show common service guesses.

Examples:
  python 04-security/port_scanner.py --host scanme.nmap.org --ports 22,80,443
  python 04-security/port_scanner.py --host 192.168.1.10 --ports 1-1024 --top-services
"""

from __future__ import annotations

import argparse
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

from automation_scripts.common import console, load_env, make_table, parse_port_spec


COMMON_SERVICES = {
    21: "ftp",
    22: "ssh",
    25: "smtp",
    53: "dns",
    80: "http",
    110: "pop3",
    123: "ntp",
    139: "smb",
    143: "imap",
    389: "ldap",
    443: "https",
    445: "smb",
    465: "smtps",
    587: "submission",
    993: "imaps",
    995: "pop3s",
    1433: "mssql",
    3306: "mysql",
    5432: "postgresql",
    6379: "redis",
    27017: "mongodb",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Scan a host for open TCP ports.")
    parser.add_argument("--host", required=True)
    parser.add_argument("--ports", required=True)
    parser.add_argument("--timeout", type=float, default=0.75)
    parser.add_argument("--workers", type=int, default=64)
    parser.add_argument("--top-services", action="store_true")
    return parser


def probe(host: str, port: int, timeout: float) -> tuple[int, bool]:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return port, sock.connect_ex((host, port)) == 0


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    ports = parse_port_spec(args.ports)
    open_ports: list[int] = []

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(probe, args.host, port, args.timeout) for port in ports]
        for future in as_completed(futures):
            port, open_ = future.result()
            if open_:
                open_ports.append(port)

    table = make_table("Open Ports", [("Port", "cyan"), ("Service", "magenta")])
    for port in sorted(open_ports):
        table.add_row(str(port), COMMON_SERVICES.get(port, "unknown"))
    console.print(table)
    if args.top_services:
        console.print(f"[green]Open ports discovered:[/green] {', '.join(str(p) for p in sorted(open_ports)) or 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

