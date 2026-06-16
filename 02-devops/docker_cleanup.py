"""Docker cleanup helper.

Usage:
  python 02-devops/docker_cleanup.py --all --volumes --dry-run
  python 02-devops/docker_cleanup.py --dangling-only

Flags:
  --all              Prune stopped containers, unused images, networks, and build cache.
  --volumes          Include dangling volumes.
  --dangling-only    Limit cleanup to dangling images.
  --dry-run          Print actions instead of running them.

Examples:
  python 02-devops/docker_cleanup.py --all --dry-run
  python 02-devops/docker_cleanup.py --all --volumes
"""

from __future__ import annotations

import argparse
import shutil
import subprocess

from automation_scripts.common import console, load_env


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prune unused Docker artifacts.")
    parser.add_argument("--all", action="store_true", help="Run a broad system prune")
    parser.add_argument("--volumes", action="store_true", help="Include volumes in prune")
    parser.add_argument("--dangling-only", action="store_true", help="Only remove dangling images")
    parser.add_argument("--dry-run", action="store_true", help="Show what would run")
    return parser


def run(cmd: list[str], dry_run: bool) -> None:
    if dry_run:
        console.print(f"[yellow]Would run[/yellow] {' '.join(cmd)}")
        return
    subprocess.run(cmd, check=False)


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    if shutil.which("docker") is None:
        console.print("[red]Docker CLI not found on PATH.[/red]")
        return 1

    if args.dangling_only:
        run(["docker", "image", "prune", "-f"], args.dry_run)
        return 0

    if args.all:
        command = ["docker", "system", "prune", "-f"]
        if args.volumes:
            command.append("--volumes")
        run(command, args.dry_run)
        return 0

    run(["docker", "container", "prune", "-f"], args.dry_run)
    run(["docker", "image", "prune", "-f"], args.dry_run)
    run(["docker", "network", "prune", "-f"], args.dry_run)
    if args.volumes:
        run(["docker", "volume", "prune", "-f"], args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

