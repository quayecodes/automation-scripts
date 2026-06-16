"""Generate an Nginx server block.

Usage:
  python 02-devops/nginx_auto_config.py --domain example.com --root /var/www/example --output example.conf
  python 02-devops/nginx_auto_config.py --domain app.example.com --upstream 127.0.0.1:3000 --tls

Flags:
  --domain      Server name to configure.
  --root        Static root directory.
  --upstream    Optional reverse proxy upstream.
  --tls         Include HTTPS-friendly server block hints.
  --output      Output file path.

Examples:
  python 02-devops/nginx_auto_config.py --domain example.com --root /srv/www/example
  python 02-devops/nginx_auto_config.py --domain app.example.com --upstream 127.0.0.1:8080 --output app.conf
"""

from __future__ import annotations

import argparse
from pathlib import Path

from automation_scripts.common import console, load_env, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an Nginx config from common deployment inputs.")
    parser.add_argument("--domain", required=True, help="Server name")
    parser.add_argument("--root", default="/var/www/html", help="Document root")
    parser.add_argument("--upstream", default="", help="Optional upstream target like 127.0.0.1:3000")
    parser.add_argument("--tls", action="store_true", help="Add TLS redirect notes")
    parser.add_argument("--output", type=Path, default=Path("nginx.conf"), help="Config output path")
    return parser


def render(domain: str, root: str, upstream: str, tls: bool) -> str:
    if upstream:
        proxy_block = f"""
    location / {{
        proxy_pass http://{upstream};
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
"""
        content_root = ""
    else:
        proxy_block = ""
        content_root = f"    root {root};\n    index index.html index.htm;\n"
    tls_notes = """
# TLS hint:
# Add your certificate directives and a 301 redirect server block here.
""" if tls else ""
    return f"""server {{
    listen 80;
    server_name {domain};

{content_root}{proxy_block}
}}
{tls_notes}"""


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    config = render(args.domain, args.root, args.upstream, args.tls)
    write_text(args.output, config)
    console.print(f"[green]Nginx config written to[/green] {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

