"""List GCP Compute Engine instances.

Usage:
  python 05-cloud/gcp_instance_lister.py --project my-project --zone us-central1-a
  python 05-cloud/gcp_instance_lister.py --project my-project --format table

Flags:
  --project     GCP project ID.
  --zone        Optional zone filter.
  --format      table or json.

Examples:
  python 05-cloud/gcp_instance_lister.py --project my-project
  python 05-cloud/gcp_instance_lister.py --project my-project --zone us-central1-a --format json
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

from automation_scripts.common import console, load_env, make_table, write_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="List Compute Engine instances for one project.")
    parser.add_argument("--project", default=os.getenv("GCP_PROJECT_ID", ""))
    parser.add_argument("--zone", default="")
    parser.add_argument("--format", choices=["table", "json"], default="table")
    parser.add_argument("--output", type=Path, default=None)
    return parser


def via_gcloud(project: str, zone: str) -> list[dict]:
    cmd = ["gcloud", "compute", "instances", "list", "--project", project, "--format=json"]
    if zone:
        cmd.extend(["--zones", zone])
    result = subprocess.run(cmd, text=True, capture_output=True, check=False)
    if result.returncode != 0:
        return []
    return json.loads(result.stdout or "[]")


def via_sdk(project: str, zone: str) -> list[dict]:
    try:
        from google.cloud import compute_v1
    except Exception as exc:
        console.print(f"[yellow]google-cloud-compute unavailable:[/yellow] {exc}")
        return []

    client = compute_v1.InstancesClient()
    instances: list[dict] = []
    try:
        for zone_name, scoped_list in client.aggregated_list(project=project):
            if zone and zone not in zone_name:
                continue
            for instance in getattr(scoped_list, "instances", []) or []:
                instances.append(
                    {
                        "name": getattr(instance, "name", ""),
                        "zone": getattr(instance, "zone", ""),
                        "status": getattr(instance, "status", ""),
                        "machineType": getattr(instance, "machine_type", ""),
                    }
                )
    except Exception as exc:
        console.print(f"[yellow]SDK lookup failed:[/yellow] {exc}")
    return instances


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    if not args.project:
        console.print("[red]Provide --project or set GCP_PROJECT_ID.[/red]")
        return 1

    instances = via_gcloud(args.project, args.zone)
    if not instances:
        instances = via_sdk(args.project, args.zone)
    table = make_table("GCP Instances", [("Name", "cyan"), ("Zone", "magenta"), ("Status", "green"), ("Machine Type", "yellow")])
    for instance in instances:
        table.add_row(
            instance.get("name", ""),
            instance.get("zone", "").rsplit("/", 1)[-1],
            instance.get("status", ""),
            instance.get("machineType", "").rsplit("/", 1)[-1],
        )
    console.print(table)

    if args.format == "json" or args.output:
        payload = json.dumps(instances, indent=2)
        if args.output:
            write_text(args.output, payload)
            console.print(f"[green]JSON written to[/green] {args.output}")
        else:
            console.print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
