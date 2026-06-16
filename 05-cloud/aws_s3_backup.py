"""Upload a directory tree to AWS S3.

Usage:
  python 05-cloud/aws_s3_backup.py --source data --bucket my-bucket --prefix backups/data --dry-run
  python 05-cloud/aws_s3_backup.py --source /var/backups --bucket ops-backups --region us-east-1

Flags:
  --source      Local directory to upload.
  --bucket      Target S3 bucket.
  --prefix      Object key prefix.
  --region      AWS region.
  --dry-run     Print upload actions without sending data.
  --exclude     Filename glob patterns to skip.

Examples:
  python 05-cloud/aws_s3_backup.py --source ./data --bucket my-bucket --dry-run
  python 05-cloud/aws_s3_backup.py --source ./data --bucket my-bucket --prefix nightly/data
"""

from __future__ import annotations

import argparse
import fnmatch
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from automation_scripts.common import console, load_env, human_bytes, make_table


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Back up a local folder to AWS S3.")
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--prefix", default="")
    parser.add_argument("--region", default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--exclude", nargs="*", default=[])
    return parser


def should_exclude(path: Path, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path.name, pattern) for pattern in patterns)


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    if not args.source.exists():
        console.print(f"[red]Source directory not found:[/red] {args.source}")
        return 1

    session = boto3.session.Session(region_name=args.region)
    s3 = session.client("s3")
    uploads = []
    for path in args.source.rglob("*"):
        if not path.is_file() or should_exclude(path, args.exclude):
            continue
        rel = path.relative_to(args.source).as_posix()
        key = f"{args.prefix.rstrip('/')}/{rel}".strip("/")
        uploads.append((path, key))

    table = make_table("S3 Backup Plan", [("Local File", "cyan"), ("S3 Key", "magenta"), ("Size", "green")])
    for path, key in uploads:
        table.add_row(str(path), key, human_bytes(path.stat().st_size))
    console.print(table)

    if args.dry_run:
        return 0

    for path, key in uploads:
        try:
            s3.upload_file(str(path), args.bucket, key)
        except (BotoCoreError, ClientError) as exc:
            console.print(f"[red]Failed[/red] {path}: {exc}")
            return 1
    console.print(f"[green]Uploaded {len(uploads)} files to s3://{args.bucket}/{args.prefix.strip('/')}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

