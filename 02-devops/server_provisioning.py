"""Generate a server provisioning script.

Usage:
  python 02-devops/server_provisioning.py --profile web --output provision.sh
  python 02-devops/server_provisioning.py --profile dev --include-docker --include-nginx --execute

Flags:
  --profile          Provisioning profile: base, web, dev, or api.
  --include-docker   Add Docker install steps.
  --include-nginx    Add Nginx install steps.
  --output           Generated shell script path.
  --execute          Run the generated shell script on Unix-like systems.

Examples:
  python 02-devops/server_provisioning.py --profile web --output bootstrap.sh
  python 02-devops/server_provisioning.py --profile api --include-docker
"""

from __future__ import annotations

import argparse
import os
import platform
import subprocess
import tempfile
from pathlib import Path

from automation_scripts.common import console, load_env, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a reproducible server bootstrap script.")
    parser.add_argument("--profile", choices=["base", "web", "dev", "api"], default="base")
    parser.add_argument("--include-docker", action="store_true")
    parser.add_argument("--include-nginx", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("provision.sh"))
    parser.add_argument("--execute", action="store_true", help="Run the generated script")
    return parser


def render(profile: str, include_docker: bool, include_nginx: bool) -> str:
    lines = ["#!/usr/bin/env bash", "set -euo pipefail", "", 'echo "Provisioning started"']
    if profile in {"web", "api"}:
        lines.extend(['echo "Installing runtime dependencies"', ""])
    if include_docker:
        lines.extend([
            'echo "Installing Docker"',
            "curl -fsSL https://get.docker.com | sh",
            "sudo usermod -aG docker $USER || true",
            "",
        ])
    if include_nginx:
        lines.extend([
            'echo "Installing Nginx"',
            "if command -v apt-get >/dev/null 2>&1; then sudo apt-get update && sudo apt-get install -y nginx; fi",
            "if command -v yum >/dev/null 2>&1; then sudo yum install -y nginx; fi",
            "",
        ])
    if profile == "dev":
        lines.extend(["echo \"Installing common dev tools\"", ""])
    lines.append('echo "Provisioning complete"')
    return "\n".join(lines) + "\n"


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    script = render(args.profile, args.include_docker, args.include_nginx)
    write_text(args.output, script)
    os.chmod(args.output, 0o755)
    console.print(f"[green]Provisioning script written to[/green] {args.output}")

    if args.execute:
        if platform.system() == "Windows":
            console.print("[red]Execution is only supported on Unix-like systems.[/red]")
            return 1
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".sh") as temp:
            temp.write(script)
            temp_path = temp.name
        subprocess.run(["bash", temp_path], check=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

