"""Disk cleanup utility.

Usage:
  python 01-system/disk_cleanup.py --paths C:\\Temp /tmp --older-than-days 7 --dry-run
  python 01-system/disk_cleanup.py --paths "%TEMP%" --older-than 10d --include-empty-dirs

Flags:
  --paths               One or more folders to inspect.
  --older-than-days     Delete files older than this number of days.
  --older-than          Alternate age format such as 30m, 6h, or 7d.
  --dry-run             Show what would be removed without deleting anything.
  --include-empty-dirs  Remove empty directories after file cleanup.
  --exclude             Paths to ignore.

Examples:
  python 01-system/disk_cleanup.py --paths C:\\Windows\\Temp --older-than-days 14
  python 01-system/disk_cleanup.py --paths ~/Downloads --dry-run
"""

from __future__ import annotations

import argparse
import os
import shutil
import stat
from datetime import datetime, timedelta
from pathlib import Path

from automation_scripts.common import console, human_bytes, load_env, make_table, parse_age, unique_existing_paths
from rich.progress import track


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Clean large and stale files from selected folders.")
    parser.add_argument("--paths", nargs="+", required=True, help="Folders to clean")
    parser.add_argument("--exclude", nargs="*", default=[], help="Paths to exclude")
    parser.add_argument("--older-than-days", type=int, default=None, help="Age threshold in days")
    parser.add_argument("--older-than", type=parse_age, default=None, help="Age threshold like 7d, 6h, or 30m")
    parser.add_argument("--dry-run", action="store_true", help="Preview deletions without removing files")
    parser.add_argument("--include-empty-dirs", action="store_true", help="Remove empty directories")
    return parser


def iter_targets(paths: list[Path], excludes: list[Path]):
    exclude_roots = [str(p).lower() for p in excludes]
    for root in paths:
        for current, dirs, files in os.walk(root):
            current_path = Path(current)
            current_lower = str(current_path).lower()
            if any(current_lower.startswith(prefix) for prefix in exclude_roots):
                dirs[:] = []
                continue
            for name in files:
                file_path = current_path / name
                if any(str(file_path).lower().startswith(prefix) for prefix in exclude_roots):
                    continue
                yield file_path


def cleanup(path: Path, cutoff: datetime, dry_run: bool, include_empty_dirs: bool) -> tuple[int, int]:
    removed_files = 0
    reclaimed_bytes = 0
    candidates = []
    for file_path in path.rglob("*"):
        try:
            if not file_path.is_file():
                continue
            stat_result = file_path.stat()
            if datetime.fromtimestamp(stat_result.st_mtime) <= cutoff:
                candidates.append((file_path, stat_result.st_size))
        except FileNotFoundError:
            continue

    for file_path, size in track(candidates, description=f"Cleaning {path}", transient=True):
        if dry_run:
            console.print(f"[yellow]Would remove[/yellow] {file_path} ({human_bytes(size)})")
        else:
            try:
                file_path.chmod(stat.S_IWRITE)
                file_path.unlink(missing_ok=True)
                console.print(f"[green]Removed[/green] {file_path}")
            except Exception as exc:
                console.print(f"[red]Failed[/red] {file_path}: {exc}")
                continue
        removed_files += 1
        reclaimed_bytes += size

    if include_empty_dirs:
        for directory in sorted([p for p in path.rglob("*") if p.is_dir()], reverse=True):
            try:
                if not any(directory.iterdir()):
                    if dry_run:
                        console.print(f"[yellow]Would remove empty directory[/yellow] {directory}")
                    else:
                        directory.rmdir()
                        console.print(f"[green]Removed directory[/green] {directory}")
            except Exception:
                continue

    return removed_files, reclaimed_bytes


def main() -> int:
    load_env()
    args = build_parser().parse_args()
    threshold = args.older_than or timedelta(days=args.older_than_days or 7)
    cutoff = datetime.now() - threshold
    paths = unique_existing_paths(args.paths)
    excludes = unique_existing_paths(args.exclude)

    if not paths:
        console.print("[red]No valid target paths were found.[/red]")
        return 1

    table = make_table("Disk Cleanup Plan", [("Path", "cyan"), ("Status", "green")])
    for path in paths:
        table.add_row(str(path), "queued")
    console.print(table)

    total_files = 0
    total_bytes = 0
    for path in paths:
        files, bytes_freed = cleanup(path, cutoff, args.dry_run, args.include_empty_dirs)
        total_files += files
        total_bytes += bytes_freed

    summary = make_table("Cleanup Summary", [("Metric", "cyan"), ("Value", "magenta")])
    summary.add_row("Files processed", str(total_files))
    summary.add_row("Space reclaimed", human_bytes(total_bytes))
    summary.add_row("Mode", "dry-run" if args.dry_run else "apply")
    console.print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

